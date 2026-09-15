"""Prepared symbolic research, immutable experimental tools and scoped checks.

The existing worker owns RPC and the research writer owns retained bytes.
Narrative findings and experimental output are unverified research. Only the
built-in kernel supplies checks of the exact structured request it executed.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import re

import jsonschema

from autotqft.backends import symbolic
from autotqft.backends.julia_process import isolated_julia
from autotqft.lattice.expressions import load
from autotqft.realization.construction_research import resolve
from autotqft.realization.lattice_research import ResearchRecords
from autotqft.realization.lattice_task import artifact_name, binding, freeze_task, json_text, read_scoped_check, read_task, reference_name
from autotqft.realization.numerical_input import prepare_numerical_input
from autotqft.realization.study_handoff import read_file
from autotqft.realization.symbolic_input import physical_parameter_scope, prepare_symbolic_input


TEXT = {"type": "string", "minLength": 1}
DRAFT = {**TEXT, "description": "Name of a draft already created with write(name, text), for example tool.txt. The draft contains the Julia source."}
OBJECT = {"type": "object"}
ROLE = "symbolic_research"
MODES = {"physical-only", "target-aware"}
LIBRARIES = ("src/SymbolicScalars.jl", "src/SymbolicParameters.jl", "src/SymbolicOperators.jl", "src/SymbolicPaulis.jl", "src/PauliAlgebra.jl", "src/SymbolicQuadratics.jl")
REPO = Path(__file__).resolve().parents[3]


def encoded(value):
    return json_text(value).encode()


def tool_validator(schema):
    """Tool input contracts are self-contained; schema resolution cannot fetch context."""
    def inspect(node):
        if isinstance(node, dict):
            if "$ref" in node or "$dynamicRef" in node:
                raise ValueError("Tool input schemas must be inline without reference resolution.")
            for value in node.values():
                inspect(value)
        elif isinstance(node, list):
            for value in node:
                inspect(value)
    inspect(schema)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def check_spec(spec, kinds):
    if (not isinstance(spec, dict) or set(spec) != {"context_mode", "parameters", "model_binding", "subject_binding", "kernels", "tools", "seconds", "memory_bytes"}
            or spec["context_mode"] not in MODES):
        raise ValueError("Invalid prepared symbolic specification.")
    if spec["context_mode"] == "physical-only" and "target_context" in kinds.values():
        raise ValueError("Target context cannot enter a physical-only task.")
    if spec["context_mode"] == "target-aware" and "target_context" not in kinds.values():
        raise ValueError("Target-aware mode requires explicitly selected context.")
    if type(spec["seconds"]) is not int or not 1 <= spec["seconds"] <= 120 or type(spec["memory_bytes"]) is not int or spec["memory_bytes"] < 1:
        raise ValueError("The prepared short-call budget needs 1..120 seconds and positive memory.")
    if not isinstance(spec["kernels"], dict) or not spec["kernels"] or any(
            not re.fullmatch(r"src/[A-Za-z][A-Za-z0-9_]*\.jl", name) for name in spec["kernels"]):
        raise ValueError("Prepared kernel libraries must have explicit relative Julia source names.")
    ordinary = {"model.json", "spec.json", "subject.json", "brief.md"}
    ordinary.update(ref["resource"].removeprefix("inputs/") for ref in spec["kernels"].values())
    if spec["context_mode"] == "target-aware":
        ordinary.add("target-context.md")
    if any(name not in ordinary and kind != "tool_history" for name, kind in kinds.items()):
        raise ValueError("Extra research inputs lack selected context provenance.")


def reopen_run(root):
    """Reopen the original research ledger and all bound payloads without execution."""
    root = Path(root)
    manifest, inputs, raw_manifest = read_task(root / "symbolic" / "inputs", role=ROLE)
    spec = json.loads(inputs["spec.json"])
    check_spec(spec, {e["name"]: e["kind"] for e in manifest["files"]})
    if spec["model_binding"] != binding(inputs["model.json"]) or spec["subject_binding"] != binding(inputs["subject.json"]):
        raise ValueError("The prepared symbolic subject changed.")
    ledger = json.loads(read_file(root, "worker/ledger.json"))["symbolic_study"]
    if ledger["input_binding"] != binding(raw_manifest) or ledger["context_mode"] != spec["context_mode"]:
        raise ValueError("Research ledger and prepared symbolic context disagree.")
    resources = {"inputs/" + name: raw for name, raw in inputs.items()}
    resources["inputs/inputs.json"] = raw_manifest
    for ordinal, ref in enumerate(ledger["research"], 1):
        key = "research/%04d/record.json" % ordinal
        if ref["resource"] != key:
            raise ValueError("Research ledger lost its complete record order.")
        raw = read_file(root / "symbolic", key, ref)
        record = json.loads(raw)
        if record["context_mode"] != spec["context_mode"]:
            raise ValueError("Research context mode differs from its prepared session.")
        resources[key] = raw
        for item in record["files"]:
            resources[item["resource"]] = read_file(root / "symbolic", item["resource"], item)
    checked = {}
    for ref in ledger["research"]:
        record = json.loads(resources[ref["resource"]])
        for source in record.get("sources", []):
            resolve(source, resources)
        if record["operation"] == "symbolic_check":
            checked[ref["resource"]] = read_check(record, resources, spec["subject_binding"])
        elif record["operation"] == "symbolic_findings":
            reports = []
            for source in record["sources"]:
                key = source["resource"]
                if key not in checked or source != {"resource": key, **binding(resources[key])}:
                    raise ValueError("Findings must cite an earlier host-retained symbolic check.")
                reports.append(checked[key])
            if (record["subject_binding"] != spec["subject_binding"] or
                    record["checked_propositions"] != reports or
                    record["narrative_authority"] != "unverified_research_notes"):
                raise ValueError("Findings differ from their original separately checked propositions.")
    return ledger, resources


def lattice_research_resources(run_root, *, proposal_run, revision, category_root):
    """Return optional references for the existing lattice feedback handoff.

    Preserve every recorded attempt and its context. This associates the exact
    physical subject with a retained candidate; it neither verifies its source
    formula nor converts symbolic reports into model/source or phase verdicts.
    It reads a recorded snapshot without waiting for or running a research role.
    """
    from autotqft.realization.study_handoff import reopen_proposal

    proposal = reopen_proposal(proposal_run, revision, category_root)
    ledger, materials = reopen_run(run_root)
    if encoded(proposal["physical"]) != materials["inputs/model.json"]:
        raise ValueError("The symbolic study belongs to a different physical candidate.")
    materials = {**materials, "research-ledger.json": encoded(ledger),
                 **{"proposal/"+name: raw for name, raw in proposal["files"].items()}}
    files, references = {}, {}
    for name, raw in materials.items():
        dest = reference_name(name, raw, prefix="symbolic")
        if not dest.endswith((".pdf", ".bin")):
            dest = dest.rsplit(".", 1)[0] + ".txt"
        files[dest] = raw
        references[name] = {"resource": "inputs/"+dest, **binding(raw)}
    spec = json.loads(materials["inputs/spec.json"])
    association = {"receiving_role": "lattice_proposer", "proposal": proposal["origin"],
        "subject": {key: proposal["record"][key] for key in ("model_binding", "source_binding")},
        "context_mode": spec["context_mode"], "physical_model_binding": spec["model_binding"],
        "symbolic_subject_binding": spec["subject_binding"], "resources": references,
        "checks": [references[ref["resource"]] for ref in ledger["research"]
                   if json.loads(materials[ref["resource"]])["operation"] == "symbolic_check"],
        "scope": "Original optional symbolic research and authenticated request-scoped checks. No source-fidelity, independent proposal-check, phase or numerical-admission authority."}
    raw = encoded(association)
    files["symbolic-"+binding(raw)["sha256"]+".json"] = raw
    return list(files.items())


def selected_tool(resource, resources, mode, visiting=None):
    """Validate a tool and its complete selected dependency closure."""
    visiting = set() if visiting is None else visiting
    if resource in visiting:
        raise ValueError("Cyclic experimental tool dependency.")
    visiting.add(resource)
    raw = resources[resource]
    record = json.loads(raw)
    if record.get("operation") != "experimental_tool" or record.get("context_mode") not in MODES:
        raise ValueError("Select a retained experimental tool version.")
    if mode == "physical-only" and record["context_mode"] != mode:
        raise ValueError("Target-aware tools and their context cannot enter a physical-only session.")
    closure = {resource: raw}
    for ref in record["files"]:
        key = resolve(ref, resources)
        closure[key] = resources[key]
    for ref in record.get("sources", []):
        key = resolve(ref, resources)
        closure[key] = resources[key]
        try:
            child = json.loads(resources[key])
        except (ValueError, UnicodeError):
            continue
        if isinstance(child, dict) and child.get("operation") == "experimental_tool":
            closure.update(selected_tool(key, resources, mode, visiting.copy())[1])
    for ref in [record["source"], record["tests"], *record["dependencies"].values()]:
        if resolve(ref, resources) not in closure:
            raise ValueError("A tool dependency is outside its retained closure.")
    return record, closure


def prepare_task(output, document, parameters, *, mode="physical-only", brief=None, target_context=None,
                 imports=(), seconds=120, memory_bytes=2*1024**3):
    """Prepare the only resources a fresh symbolic session may access."""
    if mode not in MODES or (mode == "physical-only" and target_context is not None):
        raise ValueError("Choose a fixed context mode; physical-only excludes supplied target context.")
    physical = prepare_numerical_input(document)
    names = dict(zip(document["instance"].get("parameters", {}), physical["instance"].get("parameters", {})))
    if any(name not in names for name in parameters):
        raise ValueError("Unknown selected physical coupling.")
    selection = {names[name]: kind for name, kind in parameters.items()}
    subject = prepare_symbolic_input(physical, selection)
    files = {"model.json": ("physical", encoded(physical)), "subject.json": ("symbolic_subject", encoded(subject)),
             "brief.md": ("brief", (brief or "Investigate this finite Hamiltonian and retain scoped algebraic findings and limitations.").encode())}
    kernels = {}
    for name in LIBRARIES:
        dest = Path(name).stem + ".txt"
        raw = (REPO / "prototype/jl" / name).read_bytes()
        files[dest] = ("kernel", raw)
        kernels[name] = {"resource": "inputs/"+dest, **binding(raw)}
    if target_context is not None:
        if not isinstance(target_context, str) or not target_context.strip():
            raise ValueError("Selected target context must be nonempty text.")
        files["target-context.md"] = ("target_context", target_context.encode())
    tools = []
    for run, resource in imports:
        ledger, old = reopen_run(run)
        old_spec = json.loads(old["inputs/spec.json"])
        known_tools = {ref["resource"] for ref in ledger["research"]
                       if json.loads(old[ref["resource"]])["operation"] == "experimental_tool"}
        known_tools.update(resolve(ref, old) for ref in old_spec["tools"])
        if resource not in known_tools:
            raise ValueError("Select a host-retained tool record, not generated output.")
        _, closure = selected_tool(resource, old, mode)
        for key, raw in closure.items():
            if any(raw == existing for _, existing in files.values()):
                continue
            name = "history-" + binding(raw)["sha256"] + ".txt"
            files[name] = ("tool_history", raw)
        name = next(name for name, (_, raw) in files.items() if raw == old[resource])
        tools.append({"resource": "inputs/"+name, **binding(old[resource])})
    spec = {"context_mode": mode, "parameters": selection, "kernels": kernels, "tools": tools,
            "model_binding": binding(files["model.json"][1]), "subject_binding": binding(files["subject.json"][1]),
            "seconds": seconds, "memory_bytes": memory_bytes}
    check_spec(spec, {name: kind for name, (kind, _) in files.items()})
    files["spec.json"] = ("symbolic_spec", encoded(spec))
    return freeze_task(output, role=ROLE, files=files)


def read_check(record, resources, subject_binding):
    """Check payload joins after host-record selection; never establish origin or rerun mathematics."""
    if record.get("operation") != "symbolic_check" or record["subject_binding"] != subject_binding:
        raise ValueError("The check belongs to a different physical subject.")
    prefix = next(ref["resource"][:-len("check.json")] for ref in record["files"] if ref["resource"].endswith("/check.json"))
    payloads = {ref["resource"][len(prefix):]: resources[resolve(ref, resources)] for ref in record["files"]}
    expected = {"subject_binding": subject_binding, "request_binding": binding(payloads["request.json"])}
    report = read_scoped_check(payloads["check.json"], expected)
    result = json.loads(payloads["result.json"])
    if report["checks"][0]["findings"] != result or record["request_binding"] != expected["request_binding"]:
        raise ValueError("Check output or exact request binding changed.")
    if (report["checker"]["source_binding"] != binding(payloads["checker-sources.json"]) or
            json.loads(payloads["request.json"]) != json.loads(payloads["backend/request.json"])):
        raise ValueError("Checker source or submitted request differs from the retained calculation.")
    source_bindings = {name.removeprefix("backend/"): binding(raw) for name, raw in payloads.items() if name.startswith("backend/") and name.endswith(".jl")}
    if json.loads(payloads["checker-sources.json"]) != source_bindings:
        raise ValueError("Checker source bytes differ from their recorded bindings.")
    backend_files = {name.removeprefix("backend/"): raw for name, raw in payloads.items() if name.startswith("backend/")}
    if symbolic.read_result(result["execution"], backend_files) != result:
        raise ValueError("The report changed the original Julia mathematical output.")
    return report


class Session(ResearchRecords):
    def __init__(self, run_root, task_root):
        if run_root is None or not task_root:
            raise ValueError("A fresh run and prepared symbolic task are required.")
        manifest, inputs, raw_manifest = read_task(task_root, role=ROLE)
        spec = json.loads(inputs["spec.json"])
        check_spec(spec, {e["name"]: e["kind"] for e in manifest["files"]})
        if spec["model_binding"] != binding(inputs["model.json"]) or spec["subject_binding"] != binding(inputs["subject.json"]):
            raise ValueError("The prepared symbolic subject changed.")
        expected = prepare_symbolic_input(json.loads(inputs["model.json"]), spec["parameters"])
        if encoded(expected) != inputs["subject.json"]:
            raise ValueError("The symbolic subject does not correspond to its physical model.")
        super().__init__(Path(run_root) / "symbolic")
        for name, raw in {**inputs, "inputs.json": raw_manifest}.items():
            self._store("inputs/" + name, raw)
        self.manifest, self.spec, self.subject = manifest, spec, expected
        self.mode = spec["context_mode"]
        self.ledger = {"input_binding": binding(raw_manifest), "context_mode": self.mode, "research": []}
        self.drafts = {}
        approved = {"inputs/"+e["name"] for e in manifest["files"] if e["kind"] != "tool_history"}
        for ref in spec["tools"]:
            key = self.resolve(ref)
            _, closure = selected_tool(key, self.resources, self.mode)
            approved.update(closure)
        if approved != {"inputs/"+e["name"] for e in manifest["files"]}:
            raise ValueError("Imported research contains bytes outside the selected tool closures.")

    def reference(self, resource):
        if resource not in self.resources:
            raise ValueError("Unknown immutable symbolic resource.")
        return {"resource": resource, **binding(self.resources[resource])}

    def read(self, resource):
        return read_file(self.root, resource, self.reference(resource))

    def resolve(self, ref):
        resource = resolve(ref, self.resources)
        self.read(resource)
        return resource

    def draft(self, name):
        if name not in self.drafts:
            raise ValueError("Unknown code/test draft. Create it with write(name='tool.txt', text=Julia_source), then pass code='tool.txt' or tests='tool.txt'.")
        return self.drafts[name]

    def retain(self, operation, result, files):
        # The mode and subject are host-owned, never copied from generated output.
        return self.record_research(operation, {**result, "context_mode": self.mode,
                                    "subject_binding": self.spec["subject_binding"]}, files)

    def tool(self, resource):
        known_tools = {ref["resource"] for ref in self.ledger["research"]
                       if json.loads(self.read(ref["resource"]))["operation"] == "experimental_tool"}
        known_tools.update(self.resolve(ref) for ref in self.spec["tools"])
        if resource not in known_tools:
            raise ValueError("Select a host-retained tool record, not generated output.")
        self.read(resource)
        record, closure = selected_tool(resource, self.resources, self.mode)
        for key in closure:
            self.read(key)
        return record

    def checked_record(self, resource):
        """Select a host-ledger check, never a check-shaped generated resource."""
        ref = next((ref for ref in self.ledger["research"] if ref["resource"] == resource), None)
        if ref is None or ref != self.reference(resource):
            raise ValueError("Select a host-retained symbolic check, not generated output.")
        record = json.loads(self.read(resource))
        if record.get("operation") != "symbolic_check":
            raise ValueError("Select a host-retained symbolic check, not generated output.")
        return record


def verb(properties=None, required=()):
    def decorate(function):
        schema = {"type": "object", "properties": properties or {}, "required": list(required), "additionalProperties": False}
        def call(params, worker, program):
            from autotqft.dshworker import AUTHORITY, WorkerRefused
            errors = list(jsonschema.Draft202012Validator(schema).iter_errors(params))
            if errors:
                raise WorkerRefused("invalid_request", errors[0].message[:300])
            try:
                return {"authority": AUTHORITY, **function(params, worker.symbolic_session)}
            except (ValueError, KeyError, jsonschema.ValidationError) as exc:
                raise WorkerRefused("invalid_request", str(exc)) from exc
            except OSError as exc:
                raise WorkerRefused("implementation_failure", type(exc).__name__) from exc
        call.parameters, call.__doc__ = schema, function.__doc__
        return call
    return decorate


@verb()
def describe(params, session):
    """Inspect the fixed context, complete resource catalogue, tools and declared budgets."""
    return {"context_mode": session.mode, "subject": session.reference("inputs/subject.json"),
            **({"physical_parameter_scope": session.subject["physical_parameter_scope"]}
               if "physical_parameter_scope" in session.subject else {}),
            "resources": [session.reference(k) for k in session.resources], "drafts": sorted(session.drafts),
            "tools": session.spec["tools"] + [r for r in session.ledger["research"] if json.loads(session.read(r["resource"]))["operation"] == "experimental_tool"],
            "seconds": session.spec["seconds"], "memory_bytes": session.spec["memory_bytes"],
            "kernel_files": session.spec["kernels"],
            "limits": ["Narrative and experimental outputs are unverified research.", "Checks cover only their exact structured requests.",
                       "No category, integrability, thermodynamic phase or release authority."]}


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0}}, ("resource",))
def read(params, session):
    """Read a page of an immutable resource; next_offset preserves complete access."""
    resource, offset = params["resource"], params.get("offset", 0)
    text = session.read(resource).decode()
    if offset > len(text):
        raise ValueError("Offset exceeds the complete resource.")
    end = min(len(text), offset+8000)
    return {**session.reference(resource), "text": text[offset:end], "offset": offset,
            "total_characters": len(text), "next_offset": end if end < len(text) else None}


@verb({"name": TEXT, "text": {"type": "string"}}, ("name", "text"))
def write(params, session):
    """Author or revise a text draft; retained versions remain immutable."""
    name = artifact_name(params["name"])
    session.drafts[name] = params["text"].encode()
    return {"draft": name, **binding(session.drafts[name])}


def execution_inputs(session, dependencies):
    inputs, sources = {}, []
    for name, ref in session.spec["kernels"].items():
        key = session.resolve(ref)
        inputs[name] = session.read(key)
        sources.append(session.reference(key))
    for name, resource in dependencies.items():
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*\.(jl|json|txt)", name) or name in {"main.jl", "input.json", "tool.jl", "tests.jl", "record.json"}:
            raise ValueError("Dependency names must be unreserved flat Julia, JSON or text names.")
        inputs[name] = session.read(resource)
        sources.append(session.reference(resource))
    return inputs, sources


def progress(event):
    # Worker stdout is the RPC transport, not a progress channel.
    import sys
    print("symbolic-progress " + json.dumps(event, allow_nan=False), file=sys.stderr, flush=True)


@verb({"code": DRAFT, "input": OBJECT, "dependencies": {"type": "object", "additionalProperties": TEXT},
       "outputs": {"type": "array", "items": TEXT, "uniqueItems": True}}, ("code", "input", "outputs"))
def calculate(params, session):
    """Execute a Julia draft with fixed inputs and retain complete unverified outputs."""
    code = session.draft(params["code"])
    inputs, sources = execution_inputs(session, params.get("dependencies", {}))
    inputs["input.json"] = encoded({"subject": session.subject, "input": params["input"]})
    result, files = isolated_julia(code, inputs, params["outputs"], seconds=session.spec["seconds"],
                                   memory_bytes=session.spec["memory_bytes"], observer=progress)
    return session.retain("symbolic_calculation", {"execution": result, "sources": sources}, files)


@verb({"code": DRAFT, "tests": DRAFT, "description": TEXT, "input_schema": OBJECT,
       "test_input": OBJECT, "dependencies": {"type": "object", "additionalProperties": TEXT}},
      ("code", "tests", "description", "input_schema", "test_input"))
def retain_tool(params, session):
    """Freeze and test one Julia research_tool function; self-authored tests confer no checker authority."""
    tool_validator(params["input_schema"]).validate(params["test_input"])
    inputs, sources = execution_inputs(session, params.get("dependencies", {}))
    inputs.update({"tool.jl": session.draft(params["code"]), "tests.jl": session.draft(params["tests"]),
                   "input.json": encoded({"subject": session.subject, "input": params["test_input"]})})
    code = b'using JSON\ninclude("tool.jl")\nresearch_input=JSON.parsefile("input.json")\ninclude("tests.jl")\n'
    execution, files = isolated_julia(code, inputs, [], seconds=session.spec["seconds"], memory_bytes=session.spec["memory_bytes"], observer=progress)
    prefix = "research/%04d/" % (len(session.ledger["research"])+1)
    reference = lambda name: {"resource": prefix+name, **binding(files[name])}
    record = session.retain("experimental_tool", {"description": params["description"], "input_schema": params["input_schema"],
        "self_authored_tests": execution, "sources": sources, "source": reference("tool.jl"), "tests": reference("tests.jl"),
        "dependencies": {name: reference(name) for name in inputs if name not in {"tool.jl", "tests.jl", "input.json"}}}, files)
    return {**record, "tool_version": session.reference(record["resource"])}


@verb({"tool": TEXT, "input": OBJECT}, ("tool", "input"))
def run_tool(params, session):
    """Run the selected immutable tool bytes on a newly bound input, without selecting latest."""
    record = session.tool(params["tool"])
    tool_validator(record["input_schema"]).validate(params["input"])
    refs = {Path(ref["resource"]).name: ref for ref in record["files"]}
    # Source paths inside the retained execution are preserved, even when the
    # outer task catalogue renames the original resources for import.
    original_prefix = next(ref["resource"][:-len("tool.jl")] for ref in record["files"] if ref["resource"].endswith("/tool.jl"))
    inputs = {ref["resource"][len(original_prefix):]: session.read(session.resolve(ref)) for ref in record["files"]
              if ref["resource"].startswith(original_prefix) and not ref["resource"].endswith(("/main.jl", "/stdout.txt", "/stderr.txt", "/input.json", "/Project.toml", "/Manifest.toml"))}
    inputs["input.json"] = encoded({"subject": session.subject, "input": params["input"]})
    for name in ("Project.toml", "Manifest.toml"):
        current = Path(os.environ["JULIA_VERIFY_PROJECT"]) / name
        if name not in refs or binding(current.read_bytes()) != {k: refs[name][k] for k in ("sha256", "byte_count")}:
            raise ValueError("The selected tool requires its original Julia project and dependency manifest.")
    code = b'using JSON\ninclude("tool.jl")\nvalue=research_tool(JSON.parsefile("input.json"))\nopen(joinpath(ENV["RESEARCH_OUTPUT"],"value.json"),"w") do io; JSON.print(io,value); end\n'
    execution, files = isolated_julia(code, inputs, ["value.json"], seconds=session.spec["seconds"], memory_bytes=session.spec["memory_bytes"], observer=progress)
    if execution["status"] == "completed":
        try:
            json.loads(files["output-value.json"])
        except (ValueError, UnicodeError):
            execution = {**execution, "status": "invalid_output"}
    return session.retain("experimental_tool_run", {"execution": execution, "sources": [session.reference(params["tool"])]}, files)


def build_request(session, query):
    allowed = {"operation", "operators", "relations", "unknown", "specialization", "nonzero", "equal", "branches", "budgets", "transformation", "ordering", "quadratic", "decomposition", "paths"}
    if not isinstance(query, dict) or set(query)-allowed:
        raise ValueError("Unexpected symbolic query field.")
    problem = deepcopy(session.subject["problem"])
    if set(query.get("operators", {})) & set(problem["operators"]):
        raise ValueError("A query cannot replace the prepared Hamiltonian.")
    problem["operators"].update(query.get("operators", {}))
    for name in ("relations", "unknown"):
        if name in query:
            problem[name] = query[name]
    domain = deepcopy(session.subject["domain"])
    for name in ("specialization", "nonzero", "equal"):
        if name in query:
            domain[name] = query[name]
    request = {"operation": query["operation"], "domain": domain, "problem": problem}
    for name in ("branches", "budgets", "transformation", "ordering", "quadratic", "decomposition", "paths"):
        if name in query:
            request[name] = query[name]
    return request


@verb({"query": OBJECT}, ("query",))
def check(params, session):
    """Check the exact structured proposition on this physical subject using the built-in Julia kernel."""
    session.read("inputs/subject.json")
    request = build_request(session, params["query"])
    result, files = symbolic.evaluate(request, seconds=session.spec["seconds"], memory_bytes=session.spec["memory_bytes"], observer=progress)
    raw_request, raw_result = encoded(request), encoded(result)
    source = encoded({name: binding(raw) for name, raw in files.items() if name.endswith(".jl")})
    status = {"relations_hold": "passed", "not_an_identity": "failed", "solution_space": "passed",
              "no_solution_in_declared_span": "passed", "parameter_branches": "passed",
              "complete_stabilizer_spectrum": "passed", "projected_paths_complete": "passed", "noncommuting_terms": "unsupported", "not_hermitian": "failed",
              "sector_decomposition_checked": "passed", "sector_decomposition_not_established": "failed",
              "unsupported": "unsupported", "invalid_input": "unsupported", "unresolved": "unresolved", "resource_limit": "unresolved",
              "empty_parameter_domain": "unresolved"}.get(result["status"], "implementation_failure")
    if result.get("coverage") == "unresolved":
        status = "unresolved"
    if (result["status"] == "complete_stabilizer_spectrum" and "ordering" in request
            and result["minimization"]["status"] != "complete"):
        # The complete spectrum survives a separate ordering nonresult, but
        # it does not satisfy an explicitly requested complete ordering.
        status = "unresolved"
    if result["status"] == "transformation_checked":
        status = "passed" if all(v["holds"] for v in result.values() if isinstance(v, dict) and "holds" in v) else "failed"
    if result["status"] in {"quadratic_mapping_checked", "quadratic_mapping_not_established"}:
        status = "passed" if result["mapping_holds"] else "failed"
        if status == "passed" and (result["coverage"] != "complete_physical_space" or
                result.get("spectrum_coverage", "complete_physical_space") != "complete_physical_space"):
            status = "unresolved"
    physical_scope = physical_parameter_scope(json.loads(session.read("inputs/model.json")),
        session.spec["parameters"], request["domain"].get("specialization"))
    scope = ("the formal algebraic extension and reported algebra conditions; physical applicability additionally requires the original model conditions in physical-domain.json. Relate an algebraic failure to the physical domain before using it to refute a restricted physical claim"
             if physical_scope is not None else "the declared finite representation and reported parameter conditions")
    subject = {"subject_binding": session.spec["subject_binding"], "request_binding": binding(raw_request)}
    report = {"subject": subject, "checker": {"name": "finite Julia symbolic kernel", "source_binding": binding(source)},
              "phase_assessment": "not_assessed", "checks": [{"id": "structured-request", "area": "physical_constraint", "status": status,
              "claim": "The exact structured request retained as request.json", "scope": scope,
              "findings": result}]}
    # Keep the backend's original input/output separately; a readable report
    # cannot replace the bytes actually passed to or returned by the kernel.
    payloads = {"backend/"+name: raw for name, raw in files.items()}
    payloads.update({"request.json": raw_request, "result.json": raw_result, "check.json": encoded(report), "checker-sources.json": source})
    if physical_scope is not None:
        payloads["physical-domain.json"] = encoded(physical_scope)
    retained = session.retain("symbolic_check", {"request_binding": binding(raw_request), "sources": [session.reference("inputs/subject.json")]}, payloads)
    return {**retained, "outcome": result["status"], "report_status": status,
            **({"physical_parameter_scope": physical_scope} if physical_scope is not None else {}),
            "result_resource": next(ref["resource"] for ref in retained["files"] if ref["resource"].endswith("/result.json"))}


def decomposition_input(record, resources, spec, *, request_binding):
    """Export only physical matrices at the prepared anchor from a retained check.

    Callers reopen bound resources before using this reader. Experimental source,
    descriptions, tests and target-aware context are excluded from its output.
    A different specialization needs a newly prepared physical instance.
    """
    import sympy as sp

    if spec["context_mode"] != "physical-only" or record.get("context_mode") != "physical-only":
        raise ValueError("Only physical-only checks can supply a numerical decomposition.")
    if request_binding != record.get("request_binding"):
        raise ValueError("The selected request differs from the retained decomposition check.")
    report = read_check(record, resources, spec["subject_binding"])
    check = report["checks"][0]
    result = check["findings"]
    if check["status"] != "passed" or result["status"] != "sector_decomposition_checked" or result["coverage"] != "complete_physical_space":
        raise ValueError("Numerical consumption requires a complete successful sector-decomposition check.")
    model_raw = resources["inputs/model.json"]
    subject_raw = resources["inputs/subject.json"]
    if binding(model_raw) != spec["model_binding"] or binding(subject_raw) != spec["subject_binding"]:
        raise ValueError("The prepared physical model or subject changed.")
    model, subject = json.loads(model_raw), json.loads(subject_raw)
    values = {name: symbolic.read_scalar(value) for name, value in subject["anchor"].items()}
    domain = result["domain"]
    def zero(expression):
        outcome = sp.simplify(expression).is_zero
        if outcome is None:
            raise ValueError("The parameter condition remains unresolved at the physical anchor.")
        return outcome
    for name, value in domain.get("specialization", {}).items():
        if name not in values or not zero(symbolic.read_scalar(value) - values[name]):
            raise ValueError("The checked specialization differs from the prepared physical anchor.")
    if (not all(zero(symbolic.read_scalar(value, values)) for value in domain.get("equal", [])) or
            any(zero(symbolic.read_scalar(value, values)) for value in result["nonzero_conditions"])):
        raise ValueError("The physical anchor is outside the checked parameter domain.")
    def scalar(value):
        return symbolic.scalar_expression(symbolic.read_scalar(value, values))
    def matrix(rows):
        return [[scalar(value) for value in row] for row in rows]
    data = {"context_mode": "physical-only", "basis": result["basis"], "specialization": subject["anchor"],
            "sectors": [{"dimension": s["dimension"], "label": scalar(s["label"]),
                         "map": matrix(s["map"]), "hamiltonian": matrix(s["hamiltonian"])} for s in result["sectors"]]}
    check_ref = next(ref for ref in record["files"] if ref["resource"].endswith("/check.json"))
    return model, {"model_binding": spec["model_binding"], "request_binding": request_binding,
                   "check_binding": {k: check_ref[k] for k in ("sha256", "byte_count")},
                   "data_binding": binding(encoded(data)), "data": data}


def read_decomposition(run_root, resource, *, request_binding):
    """Reopen a selected complete check for the public dense numerical consumer."""
    ledger, resources = reopen_run(run_root)
    if resource not in {r["resource"] for r in ledger["research"]}:
        raise ValueError("Select a host-retained decomposition check.")
    return decomposition_input(json.loads(resources[resource]), resources,
                               json.loads(resources["inputs/spec.json"]), request_binding=request_binding)


@verb({"check": TEXT, "request_binding": OBJECT, "max_dimension": {"type": "integer", "minimum": 1},
       "tolerance": {"type": "number", "exclusiveMinimum": 0}},
      ("check", "request_binding", "max_dimension", "tolerance"))
def numerical(params, session):
    """Consume a complete physical-only sector check with the ordinary full-spectrum numerical consumer."""
    import io
    import numpy as np
    from autotqft.lattice import interpret
    from autotqft.realization import dense_reference

    if params["check"] not in {ref["resource"] for ref in session.ledger["research"]}:
        raise ValueError("Select a host-retained decomposition check.")
    record = json.loads(session.read(params["check"]))
    for ref in record["files"]:
        session.read(session.resolve(ref))
    session.read("inputs/model.json")
    session.read("inputs/subject.json")
    model, handoff = decomposition_input(record, session.resources, session.spec,
                                          request_binding=params["request_binding"])
    estimate = dense_reference.storage_estimate(interpret(model))
    result = {"sources": [session.reference(params["check"])], "context_mode": "physical-only"}
    files = {"decomposition.json": encoded(handoff), "model.json": encoded(model)}
    try:
        if estimate["estimated_peak_bytes"] > session.spec["memory_bytes"]:
            raise dense_reference.ReferenceUnavailable("Complete numerical consumption exceeds the prepared memory budget.")
        solved = dense_reference.solve(model, max_dimension=params["max_dimension"], tolerance=params["tolerance"], decomposition=handoff)
        arrays = io.BytesIO()
        np.savez(arrays, energies=solved.energies, states=solved.states)
        files.update({"eigensystem.npz": arrays.getvalue(), "summary.json": encoded(solved.summary())})
        result["status"] = "complete_numerical_spectrum"
    except dense_reference.ReferenceUnavailable as exc:
        result.update(status="resource_or_method_unavailable", reason=str(exc))
    except dense_reference.NumericalQualityFailed as exc:
        result.update(status="numerical_quality_failed", reason=str(exc))
    return session.retain("symbolic_numerical_consumption", result, files)


@verb({"notes": TEXT, "checks": {"type": "array", "items": {"type": "object", "properties": {"resource": TEXT, "request_binding": OBJECT},
       "required": ["resource", "request_binding"], "additionalProperties": False}}}, ("notes", "checks"))
def freeze(params, session):
    """Freeze unverified narrative alongside the original, separately checked structured propositions."""
    checked, sources = [], []
    for selected in params["checks"]:
        record = session.checked_record(selected["resource"])
        for ref in record["files"]:
            session.read(session.resolve(ref))
        report = read_check(record, session.resources, session.spec["subject_binding"])
        if selected["request_binding"] != record["request_binding"]:
            raise ValueError("A predecessor check cannot qualify a revised request.")
        checked.append(report)
        sources.append(session.reference(selected["resource"]))
    return session.retain("symbolic_findings", {"sources": sources, "checked_propositions": checked,
        "narrative_authority": "unverified_research_notes"}, {"findings.md": params["notes"].encode()})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--parameters", type=Path, required=True, help="JSON mapping existing couplings to real/complex.")
    parser.add_argument("--mode", choices=sorted(MODES), default="physical-only")
    parser.add_argument("--brief", type=Path)
    parser.add_argument("--target-context", type=Path)
    parser.add_argument("--import-tool", nargs=2, action="append", default=[], metavar=("RUN_ROOT", "RESOURCE"))
    parser.add_argument("--seconds", type=int, default=120)
    parser.add_argument("--memory-bytes", type=int, default=2*1024**3)
    args = parser.parse_args(argv)
    prepare_task(args.output, load(args.model), json.loads(args.parameters.read_text()), mode=args.mode,
                 brief=args.brief.read_text() if args.brief else None,
                 target_context=args.target_context.read_text() if args.target_context else None,
                 imports=args.import_tool, seconds=args.seconds, memory_bytes=args.memory_bytes)


if __name__ == "__main__":
    main()
