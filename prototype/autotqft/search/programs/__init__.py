"""Proposal programs exposed to the DeepSeek Harness worker.

A program is a directory holding ``program.json`` (``autotqft-program@v1``)
and a module with the verb functions the manifest names.  This registry
reads manifests, binds verbs, and advertises them; it owns no science.
"""

from __future__ import annotations

import importlib
import json
from pathlib import Path

import jsonschema

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parents[3]
AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"
CONTRACTS = _REPO / "integrations" / "dsh" / "contracts"
PROGRAM_SCHEMA = CONTRACTS / "autotqft-program.v1.schema.json"
RUN_SCHEMA = CONTRACTS / "autotqft-dsh-run.v1.schema.json"
_SCHEMAS = {}


def contract(path):
    """Load one committed contract schema once."""
    key = Path(path)
    if key not in _SCHEMAS:
        _SCHEMAS[key] = json.loads(key.read_text(encoding="utf-8"))
    return _SCHEMAS[key]


def contract_errors(document, schema_path):
    """Every violation of a committed contract, as short strings (empty when it conforms)."""
    validator = jsonschema.Draft202012Validator(contract(schema_path))
    return ["%s: %s" % ("/".join(str(p) for p in e.absolute_path) or "<root>", e.message[:160])
            for e in sorted(validator.iter_errors(document), key=lambda e: list(e.absolute_path))]


class Program:
    def __init__(self, directory):
        self.directory = directory
        raw = (directory / "program.json").read_bytes()
        self.manifest = json.loads(raw)
        if self.manifest.get("schema") != "autotqft-program@v1":
            raise ValueError("program manifest schema changed: " + str(directory))
        if self.manifest.get("authority") != AUTHORITY:
            raise ValueError("program manifest authority changed: " + str(directory))
        errors = contract_errors(self.manifest, PROGRAM_SCHEMA)
        if errors:
            # An invalid manifest is never served: the worker fails loud at hello.
            raise ValueError("program manifest %s does not satisfy autotqft-program@v1: %s" % (directory.name, "; ".join(errors[:3])))
        self._verbs = {v["name"]: v for v in self.manifest["verbs"]}

    def advertise(self):
        verbs = []
        for verb in self.manifest["verbs"]:
            function = self._bind(verb)
            schema = getattr(function, "parameters", {"type": "object", "properties": {}})
            if callable(schema):
                schema = schema(self)
            verbs.append({
                "name": verb["name"], "role": verb["role"],
                "firewall_class": verb["firewall_class"],
                "description": (function.__doc__ or verb["name"]).strip().splitlines()[0],
                "parameters": schema,
                "output_schema": verb["output_schema"],
            })
        return {
            "name": self.manifest["name"], "version": self.manifest["version"],
            "coordinate": self.manifest["coordinate"],
            "firewall_class": self.manifest["firewall_class"],
            "constructor_state": self.manifest["constructor_state"],
            "heavy": self.manifest["heavy"],
            "allowed_dsh_tools": list(self.manifest["allowed_dsh_tools"]),
            "verbs": verbs,
        }

    def _bind(self, verb):
        module = importlib.import_module(verb["module"])
        return getattr(module, verb["function"])

    def call(self, verb_name, params, worker):
        from autotqft.dshworker import WorkerRefused
        verb = self._verbs.get(verb_name)
        if verb is None:
            raise WorkerRefused("invalid_request", "unknown verb " + verb_name)
        return self._bind(verb)(params, worker, self)


def registry():
    programs = {}
    for manifest in sorted(_HERE.glob("*/program.json")):
        program = Program(manifest.parent)
        programs[program.manifest["name"]] = program
    return programs


def parameters(schema):
    """Attach a static or program-local model-facing parameter schema to a verb."""
    def attach(function):
        function.parameters = schema
        return function
    return attach


@parameters({"type": "object", "properties": {}})
def describe_free_exploration(params, worker, program):
    """Describe the served category programs and their shared validation budget."""
    del params
    manifest = program.manifest
    return {
        "authority": AUTHORITY, "program": manifest["name"],
        "coordinate": manifest["coordinate"], "denominator": manifest["denominator"],
        "constructor_state": manifest["constructor_state"],
        "constructor_backed_programs_in_this_session": [
            p.manifest["name"] for p in worker._served()
            if p.manifest["name"] != manifest["name"]],
        "physical_predictions": "For a physical question, pass the positive retained_root_reference as result_id to method-development.qualify_tqft. Inspect the relevant status, then use method-development.read_tqft on its data_path. Select spin only with an explicit extension.",
        "how": "Use the served constructor tools or method-development to propose, execute, validate and revise a generated exact N/F or N/F/R method. Each method declares its complete output profile. Validate retains complete proofs without identity. For scalar braided identity, call the producer's identify with validation_ordinal and optional seconds, without reconstruction or reverification. The shared exact owners decide validity and scoped identity; no generated program changes the tool roster or trusted source.",
    }
