"""Proposal programs exposed to the DeepSeek Harness worker.

A program is a directory holding ``program.json`` (``autotqft-program@v1``)
and a module with the verb functions the manifest names.  This registry
reads manifests, binds verbs, and advertises them; it owns no science.
"""

from __future__ import annotations

import hashlib
import importlib
import json
from pathlib import Path

_HERE = Path(__file__).resolve().parent
AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"


class Program:
    def __init__(self, directory):
        self.directory = directory
        raw = (directory / "program.json").read_bytes()
        self.manifest = json.loads(raw)
        if self.manifest.get("schema") != "autotqft-program@v1":
            raise ValueError("program manifest schema changed: " + str(directory))
        if self.manifest.get("authority") != AUTHORITY:
            raise ValueError("program manifest authority changed: " + str(directory))
        self.manifest_sha256 = hashlib.sha256(raw).hexdigest()
        self._verbs = {v["name"]: v for v in self.manifest["verbs"]}

    def advertise(self):
        verbs = []
        for verb in self.manifest["verbs"]:
            function = self._bind(verb)
            verbs.append({
                "name": verb["name"], "role": verb["role"],
                "firewall_class": verb["firewall_class"],
                "description": (function.__doc__ or verb["name"]).strip().splitlines()[0],
                "parameters": getattr(function, "parameters", {"type": "object", "properties": {}}),
                "output_schema": verb["output_schema"],
            })
        return {
            "name": self.manifest["name"], "version": self.manifest["version"],
            "coordinate": self.manifest["coordinate"],
            "firewall_class": self.manifest["firewall_class"],
            "constructor_state": self.manifest["constructor_state"],
            "heavy": self.manifest["heavy"],
            "manifest_sha256": self.manifest_sha256,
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
    """Decorator attaching the model-facing JSON-Schema parameters to a verb."""
    def attach(function):
        function.parameters = schema
        return function
    return attach
