"""agent_system: the autonomous work loop, increments 1-5 (docs/design/agent-system.md).

The orchestrator loop as committed machinery: schedule (ledger `exec:` tasks, create-order
FIFO, visible skips) -> session (generated profile prompt + task prompt on an untrusted
executor backend; tool-using sessions where the kind allows it) -> adjudicate (per-kind
mechanical validator; verdicts never collapse) -> advance (ledger moves only through its
committed CLI writer; accepted artifacts land in the proposals/ inbox, never in guarded
trees).

Increment 3 adds the theory-side campaign VERB kinds --
deterministic execution of committed ops verbs with mechanical postconditions and no LLM
backend. Increment 4 adds current-state wave iteration, the advisory
algorithm-proposal contract, an allowlisted exact knife twin gate, and a local-only
harvest commit. The latter can run only from a content-bound ACCEPTED whole-set
validation manifest; a distinct machine-attestation hook covers the exact staged set.
It never reuses the human data acknowledgement and never pushes. This is an
implementation fact, not a permanent ban on untrusted AI theory proposals.

Increment 5 adds the constrained strategic controller.  One main-agent session
may nominate exactly one action from a typed, content-bound eligible-state view.
The deterministic kernel rechecks the state, action fingerprint, registered
profile capabilities, campaign snapshot, source firewall, coverage state, and
ordinary task readiness before execution.  A malformed, stale, unavailable, or
timed-out controller burns no scientific-task attempt and falls back to the
same creation-order FIFO kernel.  Session work is delegated at most one level
to the task's already registered profile; no nomination creates a command,
capability, scientific verdict, canonical write, or rule change.

The Stage-I discovery extension registers the predecessor first-positive
proposal, fresh replay, and local-profile admission-check actions.  It also
registers a successor F-only causal positive candidate: the complete normal-
return proposal batch is archived before inspection and all archived members
are checked in one homogeneous local-verifier process.  That successor has no
fresh-independent-replay, identity, novelty, admission, release, writer, or
product authority.  Each eligible action
carries the exact validated ``discovery-campaign@v1`` obligation plan as a
claim gate.  Its fingerprint binds the campaign/candidate bytes, full frozen
repository snapshot, source and scientific-control firewalls, adapter inputs,
and output accounting.  Optional enrichment and retained census/genesis work
remain visible but are never promoted into the selected discovery claim.
The action label has no verdict authority: admission-check still invokes only
the registered exact verifier/replayer.

A verb kind may declare a `ready` predicate: a not-yet-ready task (campaign still live)
is a VISIBLE WAITING skip at scheduling time -- no lease, no ledger churn, no attempt
burned; `loop` in poll mode sleeps and re-checks until the queue truly drains. Campaign
state comes from the current run summary; append-only quarantine history supplies
evidence but cannot keep a successfully resumed item falsely open or hide a current
UNRESOLVED item.

Supervision (increment 2): every attempt takes a LEASE (in_progress + a lease note);
stale leases are reclaimed, never silently stolen; a kind's attempt budget exhausting
escalates the task to `blocked` with a HUMAN-GATE note -- the async human-gate queue in
its minimal form (`gate()` lists it; the loop never blocks on a human). This
operational pause never retires a feasible scientific obligation or supports a
terminal scientific verdict. `loop()` runs
steps until NOOP, an attempt ceiling, or a consecutively-failing backend.

Executor backends are zero-trust plumbing (the CAS-backend pattern): claude-cli (tool
sessions via its allowed-tools surface), openai-compat (text only; tool sessions are a
NAMED unsupported input, never a silent degradation), fake (hermetic tests).  Sessions
are RECORDED, not replayed: full transcript in $AUTOTQFT_WORK/agent_runs/<run>/; the
committed side is artifact + agent-run@v1 manifest with content hashes and run ids only
(never machine-local absolute paths).
"""
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request

import jsonschema

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_CODE = os.path.dirname(os.path.dirname(_HERE))   # code imports (validators) stay real
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import sandbox as sandbox_rt                            # sibling module; aliased so the frozen
#                                                        backend `sandbox=` kwarg never shadows it
EXEC_PREFIX = "exec: "
VERDICTS = ("ACCEPTED", "REJECTED_CONTRACT", "PARSE_ERROR", "TIMEOUT_BUDGET",
            "RUNNER_ERROR", "NOOP")
_FAIL_NOTE = re.compile(r"^agent-run \S+: (REJECTED_CONTRACT|PARSE_ERROR|"
                        r"TIMEOUT_BUDGET|RUNNER_ERROR)")
_LEASE_NOTE = re.compile(r"^agent-lease (\S+) started=(\d+)$")
_TASK_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
_HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GIT_OID = re.compile(r"^[0-9a-f]{40,64}$")
_GUARDED_WRITER_PATHS = (
    "kb/",
    "rings/",
    "symmetry/",
    "prototype/fixtures/",
    "tasks/ledger.jsonl",
)

_STRUCTURED_PROPOSAL_EXPERIMENT_KEY = "heldout-rank4-rank5-v1"
_STRUCTURED_PROPOSAL_RULESET = (
    "bounded-tool-free-heldout-rank4-rank5@v1")
_STRUCTURED_PROPOSAL_CONTEXT = os.path.join(
    "prototype", "literature", "initial_theory_proposal_context_v1.json")
_SYMMETRY_PARAMETER_EXPERIMENT_KEY = "v4-real-llm-first-calibration-v1"
_SYMMETRY_PARAMETER_RULESET = (
    "bounded-tool-free-v4-bicharacter-selection@v1")

_DISCOVERY_CONTRACT_FILES = (
    "prototype/discovery_campaign.py",
    "prototype/discovery_claims.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_gate.py",
    "prototype/discovery_claim_registry.json",
    "prototype/theory_boundary_registry.json",
    "prototype/schemas/discovery_campaign_v1.schema.json",
    "prototype/schemas/discovery_claim_registry_v1.schema.json",
    "prototype/schemas/discovery_obligation_plan_v1.schema.json",
    "prototype/schemas/theory_candidate_v1.schema.json",
)

_FIRST_POSITIVE_IMPLEMENTATION_FILES = _DISCOVERY_CONTRACT_FILES + (
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/discovery_candidate_context.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/first_positive.py",
    "prototype/solver_verifier_contract.py",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/first_positive_runner.jl",
    "prototype/jl/first_positive_replay.jl",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/first_positive_result_v1.schema.json",
    "prototype/schemas/first_positive_replay_v1.schema.json",
    "prototype/schemas/"
    "scientific_solver_request_v1_candidate.schema.json",
    "prototype/schemas/"
    "scientific_solver_proposal_bundle_v1_candidate.schema.json",
    "prototype/schemas/"
    "scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
)

_CAUSAL_DISCOVERY_POSITIVE_IMPLEMENTATION_FILES = (
    _DISCOVERY_CONTRACT_FILES + (
        "prototype/canonical_identity.py",
        "prototype/db_schema.py",
        "prototype/discovery_candidate_context.py",
        "prototype/causal_discovery_positive.py",
        "prototype/schemas/"
        "causal_discovery_positive_result_v1_candidate.schema.json",
        "prototype/solver_verifier_causal_category_attempt.py",
        "prototype/schemas/"
        "scientific_causal_category_attempt_intent_v1_candidate.schema.json",
        "prototype/schemas/"
        "scientific_causal_category_attempt_terminal_v1_candidate.schema.json",
        "prototype/solver_verifier_normal_return_batch_archive_candidate.py",
        "prototype/solver_verifier_proposal_adapters_v2_candidate.py",
        "prototype/autotqft/__init__.py",
        "prototype/autotqft/backends/__init__.py",
        "prototype/autotqft/backends/julia_process.py",
        "prototype/solver_verifier_local_verification_batch.py",
        "prototype/solver_verifier_object_executor.py",
        "prototype/solver_verifier_contract.py",
        "prototype/schemas/"
        "scientific_verification_receipt_v1_candidate.schema.json",
        "prototype/jl/Project.toml",
        "prototype/jl/Manifest.toml",
        "prototype/jl/scientific_scalar_category_proposal_driver.jl",
        "prototype/jl/scientific_local_verification_batch_driver.jl",
    )
)
_CAUSAL_DISCOVERY_BRAIDED_POSITIVE_IMPLEMENTATION_FILES = (
    _DISCOVERY_CONTRACT_FILES + (
        "prototype/canonical_identity.py",
        "prototype/db_schema.py",
        "prototype/discovery_candidate_context.py",
        "prototype/causal_discovery_braided_positive.py",
        "prototype/schemas/"
        "causal_discovery_braided_positive_result_v1_candidate.schema.json",
        "prototype/solver_verifier_causal_category_attempt.py",
        "prototype/schemas/"
        "scientific_causal_category_attempt_intent_v1_candidate.schema.json",
        "prototype/schemas/"
        "scientific_causal_category_attempt_terminal_v1_candidate.schema.json",
        "prototype/solver_verifier_normal_return_batch_archive_candidate.py",
        "prototype/solver_verifier_proposal_adapters_v2_candidate.py",
        "prototype/autotqft/__init__.py",
        "prototype/autotqft/backends/__init__.py",
        "prototype/autotqft/backends/julia_process.py",
        "prototype/solver_verifier_local_verification_campaign.py",
        "prototype/solver_verifier_local_verification_batch.py",
        "prototype/solver_verifier_object_executor.py",
        "prototype/solver_verifier_braided_child_executor.py",
        "prototype/solver_verifier_contract.py",
        "prototype/exact_runtime_attestation.py",
        "prototype/schemas/exact_runtime_attestation_v1.schema.json",
        "prototype/schemas/"
        "scientific_verification_receipt_v1_candidate.schema.json",
        "prototype/schemas/spec_v3.schema.json",
        "prototype/jl/Project.toml",
        "prototype/jl/Manifest.toml",
        "prototype/jl/exact_runtime_probe.jl",
        "prototype/jl/scientific_scalar_category_proposal_driver.jl",
        "prototype/jl/scientific_local_verification_batch_driver.jl",
        "prototype/jl/scientific_local_verification_campaign_driver.jl",
        "prototype/jl/src/Exact.jl",
        "prototype/jl/src/Verify.jl",
    )
)
_CAUSAL_DISCOVERY_BRAIDED_IDENTITY_IMPLEMENTATION_FILES = (
    _CAUSAL_DISCOVERY_BRAIDED_POSITIVE_IMPLEMENTATION_FILES + (
        "prototype/causal_discovery_braided_identity.py",
        "prototype/schemas/"
        "causal_discovery_braided_identity_result_v1_candidate.schema.json",
        "prototype/solver_verifier_causal_survivor_identity.py",
        "prototype/solver_verifier_cr1_successor_adapter.py",
        "prototype/atlas_r_scalar_subject.py",
        "prototype/kb_identity_v2.py",
        "prototype/jl/causal_survivor_scalar_identity_driver.jl",
        "prototype/jl/src/ScalarOrbitIdentity.jl",
        "prototype/jl/src/Spine.jl",
        "prototype/jl/src/GaugeClasses.jl",
        "prototype/jl/src/CanonicalGaugeLattice.jl",
    )
)
_CAUSAL_DISCOVERY_REPLAY_IMPLEMENTATION_FILES = (
    _CAUSAL_DISCOVERY_POSITIVE_IMPLEMENTATION_FILES + (
        "prototype/causal_discovery_positive_replay.py",
        "prototype/schemas/"
        "causal_discovery_positive_independent_replay_v1_candidate.schema.json",
        "prototype/exact_runtime_attestation_v2.py",
        "prototype/solver_verifier_cr1_independent_c6.py",
        "prototype/jl/scientific_cr1_independent_c6_driver.jl",
        "prototype/jl/exact_runtime_probe.jl",
        "prototype/jl/src/Exact.jl",
        "prototype/jl/src/AtlasFIndependent.jl",
        "prototype/jl/src/AtlasRIndependent.jl",
        "prototype/schemas/exact_runtime_attestation_v1.schema.json",
        "prototype/schemas/exact_runtime_attestation_v2.schema.json",
        "prototype/schemas/spec_v3.schema.json",
    )
)
_EXTERNAL_SOURCE_VARS = (
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
)
_SOURCE_MODES = (
    "blind_production",
    "external_validation",
    "repository_only",
    "operational_evidence",
    "proposal_only",
)
_CLOSURE_KINDS = ("harvest-validate", "harvest-commit")

# Theory-reproduction trial targets: a stable target id -> the plain-language
# category description handed to the session.  No coordinates and no fixture
# reference appear here; the model must reconstruct the exact N/F/R data, and
# the committed exact checkers, not this table, decide.
_TRIAL_TARGETS = {
    "ising": (
        "the Ising modular category: three simple objects 1, psi (fermion), "
        "sigma (Ising anyon); sigma x sigma = 1 + psi, sigma x psi = sigma, "
        "psi x psi = 1"),
    "su2_level3": (
        "the su(2) level-3 premodular/braided category (rank 4, labels "
        "j=0,1/2,1,3/2; standard quantum-group conventions)"),
}


class RunnerError(Exception):
    """The backend failed operationally (never a statement about the task's content)."""


class ParseError(Exception):
    """No JSON document could be extracted from the session output."""


# ---------------------------------------------------------------- executor backends
#
# A backend is zero-trust plumbing with a frozen signature:
#   (system_prompt, task_prompt, budget_s, tools=(), cwd=None, sandbox=None,
#    max_output_tokens=None) -> {text, model, optional usage}
# The optional ``sandbox`` context (dict of profile/repo_root/run_dir/work_root/kind_name,
# assembled by ``step``) is the ONLY signature change.  Only the two coding-agent CLIs run
# inside the OS sandbox; ``fake`` and ``openai-compat`` reject a non-None ``sandbox`` rather
# than silently ignore it.  A sandboxed backend returns an extra ``sandbox_record`` key.


def _host_of(url):
    """Hostname of an API base URL, or None when unset (the backend then pins its default)."""
    if not url:
        return None
    return urllib.parse.urlsplit(url if "://" in url else "//" + url).hostname


def _run_fake(system_prompt, task_prompt, budget_s, tools=(), cwd=None,
              sandbox=None, max_output_tokens=None):
    if sandbox is not None:
        raise RunnerError("fake backend never sandboxes")
    if max_output_tokens is not None and (
            type(max_output_tokens) is not int or max_output_tokens <= 0):
        raise RunnerError("fake backend received an invalid output-token budget")
    path = os.environ.get("AUTOTQFT_AGENT_FAKE_OUTPUT")
    if not path:
        raise RunnerError("fake backend needs AUTOTQFT_AGENT_FAKE_OUTPUT=<file>")
    return {"text": open(path).read(), "model": "fake"}


def _run_claude_cli(system_prompt, task_prompt, budget_s, tools=(), cwd=None,
                    sandbox=None, max_output_tokens=None):
    if max_output_tokens is not None:
        raise RunnerError(
            "claude-cli has no exact output-token budget observation route")
    model = os.environ.get("AUTOTQFT_AGENT_MODEL")
    if sandbox is not None:
        argv = ["claude", "-p", "--output-format", "text",
                "--append-system-prompt", system_prompt,
                "--dangerously-skip-permissions"]
        if tools:
            argv += ["--allowedTools", ",".join(tools)]
        host = _host_of(os.environ.get("ANTHROPIC_BASE_URL")) or "api.anthropic.com"
        try:
            res = sandbox_rt.run_sandboxed(
                argv, stdin_text=task_prompt, budget_s=budget_s,
                plumbing_hosts=[host],
                plumbing_env=["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN",
                              "ANTHROPIC_BASE_URL", "AUTOTQFT_AGENT_MODEL"],
                **_sandbox_run_kwargs(sandbox))
        except sandbox_rt.SandboxUnavailable as exc:
            raise RunnerError("claude-cli sandbox unavailable: %s" % exc)
        if res["exit"] != 0:
            raise RunnerError("claude-cli exit %d: %s" % (
                res["exit"], (res["stderr"] or "").strip()[-400:]))
        return {"text": res["stdout"], "model": model or "claude-cli-default",
                "sandbox_record": res["sandbox_record"]}
    cmd = ["claude", "-p", "--output-format", "text",
           "--append-system-prompt", system_prompt]
    if tools:
        cmd += ["--allowedTools", ",".join(tools)]
    if model:
        cmd += ["--model", model]
    r = subprocess.run(
        cmd, input=task_prompt, capture_output=True, text=True,
        timeout=_timeout_seconds(budget_s), cwd=cwd)
    if r.returncode != 0:
        raise RunnerError("claude-cli exit %d: %s" % (r.returncode,
                                                      (r.stderr or "").strip()[-400:]))
    return {"text": r.stdout, "model": model or "claude-cli-default"}


def _run_codex_cli(system_prompt, task_prompt, budget_s, tools=(), cwd=None,
                   sandbox=None, max_output_tokens=None):
    if max_output_tokens is not None:
        raise RunnerError(
            "codex-cli has no exact output-token budget observation route")
    if sandbox is None:
        raise RunnerError("codex-cli only runs sandboxed")
    model = os.environ.get("AUTOTQFT_CODEX_MODEL")
    codex_relay = os.environ.get("AUTOTQFT_CODEX_BASE_URL")
    run_kwargs = _sandbox_run_kwargs(sandbox)
    out_dir = os.path.join(sandbox["run_dir"], "out")
    # codex has no separate system-prompt channel; the combined text is what prompt_sha256
    # covers upstream, and the last agent message returns through /out as a transport file.
    argv = ["codex", "exec", "--sandbox", "danger-full-access",
            "--skip-git-repo-check", "-C", "/repo",
            "--output-last-message", "/out/.codex_last_message.txt", "-"]
    plumbing_env = ["OPENAI_API_KEY", "AUTOTQFT_CODEX_BASE_URL", "AUTOTQFT_CODEX_MODEL"]
    codex_home_out, prev_codex_home = None, os.environ.get("CODEX_HOME")
    if codex_relay:
        # Vendor-native default is OPENAI_API_KEY with no config; a custom relay needs a
        # generated provider config.  codex uses ONE CODEX_HOME for both its config and its
        # runtime state, so that home must be WRITABLE -- a read-only mount makes codex fail
        # to start its app-server.  Place it under the writable /out exit mount and point
        # CODEX_HOME there (a container path, inherited by name); the whole transport home is
        # deleted from the collected out dir after the run.  The base_url key is composed (not
        # a source-literal endpoint) so the relay value never appears in committed code.
        codex_home_out = os.path.join(out_dir, ".codex-home")
        os.makedirs(codex_home_out, exist_ok=True)
        toml_lines = ['model_provider = "custom"',
                      'preferred_auth_method = "apikey"']
        if model:
            toml_lines.append('model = "%s"' % model)
        toml_lines += ['', "[model_providers.custom]",
                       'name = "custom"',                  # codex rejects an unnamed provider
                       '%s = "%s"' % ("base_url", codex_relay),
                       'env_key = "OPENAI_API_KEY"',       # read the key the backend passes by name
                       'wire_api = "responses"',
                       "requires_openai_auth = true"]
        with open(os.path.join(codex_home_out, "config.toml"), "w") as handle:
            handle.write("\n".join(toml_lines) + "\n")
        os.environ["CODEX_HOME"] = "/out/.codex-home"
        plumbing_env.append("CODEX_HOME")
    host = _host_of(codex_relay) or "api.openai.com"
    try:
        res = sandbox_rt.run_sandboxed(
            argv, stdin_text=system_prompt + "\n\n" + task_prompt, budget_s=budget_s,
            plumbing_hosts=[host], plumbing_env=plumbing_env, **run_kwargs)
    except sandbox_rt.SandboxUnavailable as exc:
        raise RunnerError("codex-cli sandbox unavailable: %s" % exc)
    finally:
        if codex_relay:
            if prev_codex_home is None:
                os.environ.pop("CODEX_HOME", None)
            else:
                os.environ["CODEX_HOME"] = prev_codex_home
    if res["exit"] != 0:
        raise RunnerError("codex-cli exit %d: %s" % (
            res["exit"], (res["stderr"] or "").strip()[-400:]))
    transport = os.path.join(out_dir, ".codex_last_message.txt")
    if not os.path.isfile(transport):
        raise RunnerError("codex-cli produced no last-message transport file")
    text = open(transport).read()
    os.remove(transport)                                   # transport, never a collected artifact
    if codex_home_out and os.path.isdir(codex_home_out):
        shutil.rmtree(codex_home_out, ignore_errors=True)  # transport home, not an artifact
    return {"text": text, "model": model or "codex-cli-default",
            "sandbox_record": res["sandbox_record"]}


def _sandbox_run_kwargs(sandbox):
    """Split the step-assembled sandbox context into run_sandboxed's mount/profile args."""
    return {
        "profile": sandbox["profile"],
        "repo_root": sandbox["repo_root"],
        "run_dir": sandbox["run_dir"],
        "work_root": sandbox["work_root"],
        "kind_name": sandbox["kind_name"],
    }


def _run_openai_compat(system_prompt, task_prompt, budget_s, tools=(), cwd=None,
                       sandbox=None, max_output_tokens=None):
    if sandbox is not None:
        raise RunnerError("openai-compat backend never sandboxes (text-only bare HTTP)")
    if tools:
        raise RunnerError("openai-compat backend has no tool-using sessions "
                          "(UNSUPPORTED input, not a degradation); use claude-cli or "
                          "the adopted runtime backend")
    base = os.environ.get("AUTOTQFT_AGENT_ENDPOINT")
    model = os.environ.get("AUTOTQFT_AGENT_MODEL")
    if not base or not model:
        raise RunnerError("openai-compat backend needs AUTOTQFT_AGENT_ENDPOINT and "
                          "AUTOTQFT_AGENT_MODEL (machine-local .autotqft/env.local)")
    body_document = {"model": model, "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": task_prompt}]}
    if max_output_tokens is not None:
        if type(max_output_tokens) is not int or max_output_tokens <= 0:
            raise RunnerError(
                "openai-compat received an invalid output-token budget")
        body_document["max_tokens"] = max_output_tokens
    body = json.dumps(body_document).encode()
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    key = os.environ.get("AUTOTQFT_AGENT_API_KEY")
    if key:
        req.add_header("Authorization", "Bearer " + key)
    try:
        with urllib.request.urlopen(
                req, timeout=_timeout_seconds(budget_s)) as resp:
            doc = json.load(resp)
    except Exception as e:                                             # noqa: BLE001
        raise RunnerError("openai-compat request failed: %s" % str(e)[:400])
    try:
        return {
            "text": doc["choices"][0]["message"]["content"],
            "model": model,
            "usage": doc.get("usage"),
        }
    except (KeyError, IndexError, TypeError):
        raise RunnerError("openai-compat: unexpected response shape")


BACKENDS = {"fake": _run_fake, "claude-cli": _run_claude_cli,
            "codex-cli": _run_codex_cli, "openai-compat": _run_openai_compat}


# ---------------------------------------------------------------- helpers

def _timeout_seconds(budget_s):
    """Zero disables an operational agent/verb watchdog."""
    if budget_s < 0:
        raise ValueError("agent budget must be nonnegative")
    return None if budget_s == 0 else budget_s


def _generation_record(configuration, budget_s, tools, usage):
    """Normalize one authority-free configured/observed generation envelope."""
    if configuration is None:
        return None
    if (
            set(configuration) != {
                "max_output_tokens", "feedback_round_count"} or
            type(configuration["max_output_tokens"]) is not int or
            configuration["max_output_tokens"] <= 0 or
            configuration["feedback_round_count"] != 0):
        raise RunnerError("experimental generation configuration is invalid")
    normalized_usage = None
    if usage is not None:
        if not isinstance(usage, dict):
            raise RunnerError("backend generation usage is not an object")
        source_keys = {
            "input_tokens": ("input_tokens", "prompt_tokens"),
            "output_tokens": ("output_tokens", "completion_tokens"),
            "total_tokens": ("total_tokens",),
        }
        normalized_usage = {}
        for target, alternatives in source_keys.items():
            matches = [usage[key] for key in alternatives if key in usage]
            if len(matches) != 1 or type(matches[0]) is not int or matches[0] < 0:
                raise RunnerError("backend generation usage is incomplete")
            normalized_usage[target] = matches[0]
        if normalized_usage["total_tokens"] != (
                normalized_usage["input_tokens"] +
                normalized_usage["output_tokens"]):
            raise RunnerError("backend generation token accounting differs")
    return {
        "protocol": "bounded-agent-generation-observation@v1-candidate",
        "configured_wall_time_budget_seconds": budget_s,
        "configured_max_output_tokens": configuration["max_output_tokens"],
        "configured_tools": list(tools),
        "configured_tool_count": len(tools),
        "feedback_round_count": configuration["feedback_round_count"],
        "reported_usage": normalized_usage,
        "reported_usage_complete": normalized_usage is not None,
        "actual_hidden_compute_equality_attested": False,
        "scientific_authority": False,
        "execution_authority": False,
        "permanent_proposer_role_authority": False,
    }

def _sha256(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


_LOCAL_PATH = re.compile(r"(/Users/|/home/|[A-Za-z]:\\\\)")


def _no_local_paths(doc):
    """Committed artifacts must be machine-portable: reject local absolute paths."""
    m = _LOCAL_PATH.search(json.dumps(doc))
    if m:
        raise ValueError("artifact carries a machine-local absolute path (%s...) -- "
                         "manifests and artifacts hold run ids and repo-relative "
                         "refs only" % m.group(0))


def _no_absolute_strings(value, where="document"):
    """Reject any absolute filesystem string from a portable control artifact."""
    if isinstance(value, dict):
        for key, item in value.items():
            _no_absolute_strings(item, "%s.%s" % (where, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _no_absolute_strings(item, "%s[%d]" % (where, index))
    elif isinstance(value, str):
        if value.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", value):
            raise ValueError(
                "%s contains an absolute filesystem path" % where)


def _extract_json(text):
    """The single JSON object in the session output (fences and prose tolerated)."""
    i, j = text.find("{"), text.rfind("}")
    if i < 0 or j <= i:
        raise ParseError("no JSON object delimiters in output (%d chars)" % len(text))
    try:
        return json.loads(text[i:j + 1])
    except ValueError as e:
        raise ParseError("JSON extraction failed: %s" % e)


# ---------------------------------------------------------------- the system

class AgentSystem:
    def __init__(self, root=None, work=None):
        self.root = root or _REPO_CODE
        self.work = work or os.path.expanduser(
            os.environ.get("AUTOTQFT_WORK", "~/autoTQFT-data/work"))
        # A discovery adapter is committed executable plumbing, not a command
        # supplied by the controller.  The production registry is fixed by
        # repository code; hermetic tests replace this private instance map.
        self._discovery_adapters = self._default_discovery_adapters()
        self.kinds = self._build_kinds()
        self._enforce_sandbox_registry()

    def _build_kinds(self):
        """The per-kind registry, as a method so a construction-time subclass can inject a
        kind and exercise the tool-kind sandbox rule (see _enforce_sandbox_registry)."""
        return {
            "propose-lattice-model": {
                "profile": "proposer", "prompt": self._prompt_lattice_model,
                "adjudicate": self._adjudicate_lattice_model,
                "dest": os.path.join("proposals", "lattice_models"),
                "slug_key": "model", "tools": (), "budget_s": 900, "max_attempts": 3,
            },
            "experimental-propose-structured-ansatz": {
                "profile": "theory-proposer-experiment",
                "ready": self._ready_structured_ansatz_experiment,
                "prompt": self._prompt_structured_ansatz_experiment,
                "adjudicate": self._adjudicate_structured_ansatz_experiment,
                "dest": os.path.join("proposals", "theory"),
                "slug_key": "arm", "tools": (), "budget_s": 1800,
                "max_attempts": 2,
                "allowed_backends": ("openai-compat", "fake"),
                "generation": {
                    "max_output_tokens": 4096,
                    "feedback_round_count": 0,
                },
            },
            "experimental-propose-symmetry-parameter": {
                "profile": "theory-proposer-experiment",
                "ready": self._ready_symmetry_parameter_experiment,
                "prompt": self._prompt_symmetry_parameter_experiment,
                "adjudicate": self._adjudicate_symmetry_parameter_experiment,
                "dest": os.path.join("proposals", "theory"),
                "slug_key": "arm", "tools": (), "budget_s": 1800,
                "max_attempts": 2,
                "allowed_backends": ("openai-compat", "fake"),
                "generation": {
                    "max_output_tokens": 4096,
                    "feedback_round_count": 0,
                },
            },
            "audit-claims": {
                "profile": "claims-audit", "prompt": self._prompt_audit,
                "adjudicate": self._adjudicate_report,
                "dest": os.path.join("proposals", "audits"),
                "slug_key": "audit", "audit": "claims-audit",
                "tools": ("Read", "Glob", "Grep", "Bash"),
                "sandbox": {"extra_egress": [], "workspace": False},
                "budget_s": 1500, "max_attempts": 2,
            },
            "audit-docs-consistency": {
                "profile": "docs-consistency", "prompt": self._prompt_audit,
                "adjudicate": self._adjudicate_report,
                "dest": os.path.join("proposals", "audits"),
                "slug_key": "audit", "audit": "docs-consistency",
                "tools": ("Read", "Glob", "Grep", "Bash"),
                "sandbox": {"extra_egress": [], "workspace": False},
                "budget_s": 1500, "max_attempts": 2,
            },
            "algorithm-proposal": {
                "profile": "algorithm-proposer",
                "ready": self._ready_algorithm_digest,
                "prompt": self._prompt_algorithm_proposal,
                "adjudicate": self._adjudicate_algorithm_proposal,
                "dest": os.path.join("proposals", "algorithms"),
                "slug_key": "proposal",
                "tools": ("Read", "Glob", "Grep", "Bash"),
                "sandbox": {"extra_egress": [], "workspace": False},
                "budget_s": 1800, "max_attempts": 2,
            },
            "theory-reproduction-trial": {
                "profile": "proposer", "prompt": self._prompt_theory_reproduction,
                "adjudicate": self._adjudicate_theory_reproduction,
                "dest": "test_trials",
                "slug_key": "target", "tools": (), "budget_s": 1800,
                "max_attempts": 3,
                "sandbox": {"extra_egress": [], "workspace": False},
            },
            "theory-reproduction-trial-assisted": {
                "profile": "proposer", "prompt": self._prompt_theory_reproduction,
                "adjudicate": self._adjudicate_theory_reproduction,
                "dest": "test_trials",
                "slug_key": "target", "tools": ("Bash", "Read"), "budget_s": 3600,
                "max_attempts": 3,
                "sandbox": {"extra_egress": [], "workspace": True},
            },
            "campaign-retry-wave": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_campaign_exited,
                "execute": self._exec_retry_wave,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 300, "max_attempts": 2,
            },
            "harvest-validate": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_campaign_exited,
                "execute": self._exec_harvest_validate,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 600, "max_attempts": 2,
            },
            "wall-digest": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_campaign_exited,
                "execute": self._exec_wall_digest,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 300, "max_attempts": 2,
            },
            "campaign-next-wave": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_campaign_exited,
                "execute": self._exec_next_wave,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 300, "max_attempts": 2,
            },
            "knife-trial": {
                "executor": "verb", "profile": "orchestrator",
                "execute": self._exec_knife_trial,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "protocol", "budget_s": 1800, "max_attempts": 2,
            },
            "harvest-commit": {
                "executor": "verb", "profile": "orchestrator",
                "execute": self._exec_harvest_commit,
                "commit_after_accept": True,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 0, "max_attempts": 2,
            },
            "discovery-theory-proposal": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_discovery_action,
                "execute": self._exec_discovery_action,
                "discovery_action_role": "proposal",
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "candidate_record_id",
                "budget_s": 0, "max_attempts": 2,
            },
            "discovery-candidate-replay": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_discovery_action,
                "execute": self._exec_discovery_action,
                "discovery_action_role": "replay",
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "candidate_record_id",
                "budget_s": 0, "max_attempts": 2,
            },
            "discovery-candidate-admission": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_discovery_action,
                "execute": self._exec_discovery_action,
                "discovery_action_role": "admission_check",
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "candidate_record_id",
                "budget_s": 0, "max_attempts": 2,
            },
        }

    def _enforce_sandbox_registry(self):
        """Normalize every declared sandbox profile and fail construction closed on a
        tool-using kind that lacks one: an honor-system `--allowedTools` surface with no
        OS wall is a registration error, not a run-time surprise."""
        for name, kind in self.kinds.items():
            allowed_backends = kind.get("allowed_backends")
            if allowed_backends is not None and (
                    not isinstance(allowed_backends, tuple) or
                    not allowed_backends or
                    len(set(allowed_backends)) != len(allowed_backends) or
                    any(value not in BACKENDS for value in allowed_backends)):
                raise ValueError(
                    "kind %s has an invalid backend allowlist" % name)
            if kind.get("generation") is not None:
                _generation_record(
                    kind["generation"], kind["budget_s"], kind["tools"], None)
            if kind.get("sandbox") is not None:
                kind["sandbox"] = sandbox_rt.validate_sandbox_profile(kind["sandbox"])
            elif kind.get("tools"):
                raise ValueError(
                    "kind %s declares tools but no sandbox profile; a tool-using session "
                    "must run sandboxed" % name)

    def _p(self, *parts):
        return os.path.join(self.root, *parts)

    # -------------------------------- claim-gated discovery action registry

    def _default_discovery_adapters(self):
        """Committed adapters that may back a discovery scheduling action.

        Merely naming one of these IDs in a ledger directive grants no command
        surface.  Eligibility also requires every implementation file to be
        present in, and byte-identical to, the discovery campaign's frozen Git
        snapshot.  The first-positive files are intentionally registered ahead
        of availability: until their owning increment lands, those actions are
        visible CONTROL_GUARD skips rather than placeholder commands.
        """
        return {
            "causal-category-braided-identity@v1-candidate": {
                "action_kind": "discovery-theory-proposal",
                "operation": (
                    "causal_archive_qualified_persistent_f_then_dependent_r_"
                    "first_positive_then_post_freeze_sp2_identity"),
                "source_phase": "source_blind",
                "implementation_files":
                    _CAUSAL_DISCOVERY_BRAIDED_IDENTITY_IMPLEMENTATION_FILES,
                "input_artifact_role": None,
                "result_contract":
                    "causal-discovery-braided-identity-result@v1-candidate",
                "allowed_blocking_claims": ("object_existence",),
                "execute": self._exec_discovery_causal_braided_identity,
            },
            "causal-category-braided-positive@v1-candidate": {
                "action_kind": "discovery-theory-proposal",
                "operation": (
                    "causal_archive_qualified_persistent_f_then_dependent_r_"
                    "first_positive"),
                "source_phase": "source_blind",
                "implementation_files":
                    _CAUSAL_DISCOVERY_BRAIDED_POSITIVE_IMPLEMENTATION_FILES,
                "input_artifact_role": None,
                "result_contract":
                    "causal-discovery-braided-positive-result@v1-candidate",
                "allowed_blocking_claims": ("object_existence",),
                "execute": self._exec_discovery_causal_braided_positive,
            },
            "causal-category-positive@v1-candidate": {
                "action_kind": "discovery-theory-proposal",
                "operation": "causal_archive_qualified_batch_first_positive",
                "source_phase": "source_blind",
                "implementation_files":
                    _CAUSAL_DISCOVERY_POSITIVE_IMPLEMENTATION_FILES,
                "input_artifact_role": None,
                "result_contract":
                    "causal-discovery-positive-result@v1-candidate",
                "allowed_blocking_claims": ("object_existence",),
                "execute": self._exec_discovery_causal_positive,
            },
            "causal-category-positive-replay@v1-candidate": {
                "action_kind": "discovery-candidate-replay",
                "operation": "fresh_independent_atlas_f_replay",
                "source_phase": "source_blind",
                "implementation_files":
                    _CAUSAL_DISCOVERY_REPLAY_IMPLEMENTATION_FILES,
                "input_artifact_role":
                    "causal_discovery_positive_result",
                "input_contract":
                    "causal-discovery-positive-result@v1-candidate",
                "result_contract":
                    "causal-discovery-positive-independent-replay@v1-candidate",
                "allowed_blocking_claims": ("object_existence",),
                "execute": self._exec_discovery_causal_positive_replay,
            },
            "first-positive-proposal@v1": {
                "action_kind": "discovery-theory-proposal",
                "operation": "untrusted_first_positive_search",
                "source_phase": "source_blind",
                "implementation_files": _FIRST_POSITIVE_IMPLEMENTATION_FILES,
                "input_artifact_role": None,
                "result_contract": "first-positive-result@v1",
                "runtime_attestation_contract":
                    "exact-runtime-attestation@v1",
                "execute": self._exec_discovery_first_positive,
            },
            "first-positive-replay@v1": {
                "action_kind": "discovery-candidate-replay",
                "operation": "fresh_exact_profile_replay",
                "source_phase": "source_blind",
                "implementation_files": _FIRST_POSITIVE_IMPLEMENTATION_FILES,
                "input_artifact_role": "first_positive_result",
                "input_contract": "verified-first-positive-result@v1",
                "result_contract": "first-positive-replay@v1",
                "runtime_attestation_contract":
                    "exact-runtime-attestation@v1",
                "execute": self._exec_discovery_first_positive_replay,
            },
            "first-positive-object-admission@v1": {
                "action_kind": "discovery-candidate-admission",
                "operation": "mechanical_exact_profile_admission_replay",
                "source_phase": "source_blind",
                "implementation_files": _FIRST_POSITIVE_IMPLEMENTATION_FILES,
                "input_artifact_role": "first_positive_result",
                "input_contract": "verified-first-positive-result@v1",
                "result_contract": "first-positive-replay@v1",
                "runtime_attestation_contract":
                    "exact-runtime-attestation@v1",
                # Reference-scoped novelty needs the separate exact novelty
                # dossier.  This local-profile adapter may never impersonate it.
                "allowed_blocking_claims": ("object_existence",),
                "execute": self._exec_discovery_first_positive_replay,
            },
        }

    @staticmethod
    def _regular_local_file(path, label):
        if (
            not isinstance(path, str) or not path or
            os.path.islink(path) or not os.path.isfile(path)
        ):
            raise ValueError("%s is absent, non-regular, or a symlink" % label)
        return os.path.realpath(path)

    @staticmethod
    def _regular_local_directory(path, label):
        if (
            not isinstance(path, str) or not path or
            os.path.islink(path) or not os.path.isdir(path)
        ):
            raise ValueError("%s is absent, non-directory, or a symlink" % label)
        return os.path.realpath(path)

    def _frozen_implementation_binding(self, snapshot, adapter_id, adapter):
        files = []
        for rel in adapter.get("implementation_files", ()):
            rel = self._repo_rel(rel)
            path = self._p(*rel.split("/"))
            if os.path.islink(path) or not os.path.isfile(path):
                raise ValueError(
                    "discovery adapter %s is unavailable: %s" %
                    (adapter_id, rel))
            current = open(path, "rb").read()
            committed = subprocess.run(
                ["git", "-C", self.root, "show", snapshot + ":" + rel],
                capture_output=True)
            if committed.returncode != 0 or committed.stdout != current:
                raise ValueError(
                    "discovery adapter %s is not frozen at the campaign "
                    "snapshot: %s" % (adapter_id, rel))
            files.append({"file": rel, "sha256": _sha256(current)})
        if not files:
            raise ValueError(
                "discovery adapter %s has no bound implementation" % adapter_id)
        runtime_contract = adapter.get("runtime_attestation_contract")
        if runtime_contract not in (None, "exact-runtime-attestation@v1"):
            raise ValueError(
                "discovery adapter %s has an unsupported runtime-attestation "
                "contract" % adapter_id)
        if (
            adapter.get("result_contract") in {
                "first-positive-result@v1", "first-positive-replay@v1",
            } and
            runtime_contract != "exact-runtime-attestation@v1"
        ):
            raise ValueError(
                "discovery adapter %s omitted its required runtime "
                "attestation" % adapter_id)
        public = {
            "id": adapter_id,
            "action_kind": adapter["action_kind"],
            "operation": adapter["operation"],
            "source_phase": adapter["source_phase"],
            "input_artifact_role": adapter.get("input_artifact_role"),
            "input_contract": adapter.get("input_contract"),
            "result_contract": adapter.get("result_contract"),
            "runtime_attestation_contract": runtime_contract,
            "allowed_blocking_claims": list(
                adapter.get("allowed_blocking_claims", ())),
            "implementation_files": files,
        }
        public["capability_sha256"] = _sha256(self._canonical_json(public))
        return public

    def _frozen_discovery_repository(self, snapshot):
        """Bind every executable repository input despite kernel-owned writes.

        ``tasks/ledger.jsonl`` and ``proposals/{control,ops}/`` are the two
        state surfaces the existing loop necessarily changes between typed
        state construction and lease.  Neither is imported or used as a
        discovery scientific input.  Every other tracked path must match the
        campaign snapshot, and every other untracked path is rejected.
        """
        commit = snapshot["commit_sha"]
        expected_tree = snapshot["tree_sha"]
        head = self._git("rev-parse", "HEAD").stdout.strip()
        tree = self._git("rev-parse", "HEAD^{tree}").stdout.strip()
        if head != commit or tree != expected_tree:
            raise ValueError(
                "discovery action requires the exact campaign commit and tree")
        pathspec = (
            ".",
            ":(exclude)tasks/ledger.jsonl",
            ":(exclude)proposals/control/**",
            ":(exclude)proposals/ops/**",
        )
        for cached in (False, True):
            argv = ["diff", "--quiet"]
            if cached:
                argv.append("--cached")
            argv.extend(["HEAD", "--", *pathspec])
            result = self._git(*argv, check=False)
            if result.returncode == 1:
                raise ValueError(
                    "tracked discovery inputs differ from the campaign snapshot")
            if result.returncode != 0:
                raise ValueError("cannot audit the discovery worktree snapshot")
        untracked = self._git(
            "ls-files", "--others", "--exclude-standard").stdout.splitlines()
        unsafe = [
            path for path in untracked
            if not (
                path == "tasks/ledger.jsonl" or
                path.startswith("proposals/control/") or
                path.startswith("proposals/ops/"))
        ]
        if unsafe:
            raise ValueError(
                "untracked discovery input is outside the kernel-owned "
                "runtime surfaces: %s" % unsafe[0])
        return {
            "head": head,
            "tree": tree,
            "worktree_policy":
                "all_inputs_frozen_except_ledger_and_control_ops_records",
            "mutable_noninput_paths": [
                "tasks/ledger.jsonl",
                "proposals/control/**",
                "proposals/ops/**",
            ],
        }

    def _discovery_action_context(self, directive):
        """Recompute the complete private context and portable claim gate.

        Local campaign/candidate/result paths live only in the machine-local
        registry.  The controller sees content identities and item counts, not
        paths.  Every call reparses and revalidates the campaign and therefore
        serves both eligibility construction and the pre-lease fresh check.
        """
        params = directive.get("params")
        if not isinstance(params, dict) or set(params) != {"campaign", "adapter"}:
            raise ValueError(
                "a discovery directive needs exactly campaign and adapter IDs")
        campaign_id = params["campaign"]
        adapter_id = params["adapter"]
        if (
            not isinstance(campaign_id, str) or not campaign_id or
            not isinstance(adapter_id, str) or not adapter_id
        ):
            raise ValueError("discovery campaign and adapter IDs must be non-empty")
        adapter = self._discovery_adapters.get(adapter_id)
        if not isinstance(adapter, dict):
            raise ValueError(
                "discovery adapter %s is not registered" % adapter_id)
        if adapter.get("action_kind") != directive["kind"]:
            raise ValueError(
                "discovery adapter %s is not registered for %s" %
                (adapter_id, directive["kind"]))
        if not callable(adapter.get("execute")):
            raise ValueError(
                "discovery adapter %s has no registered executor" % adapter_id)

        registry = self._registry().get("campaigns", {})
        if not isinstance(registry, dict):
            raise ValueError("operational campaign registry must contain an object")
        entry = registry.get(campaign_id)
        if not isinstance(entry, dict) or entry.get("kind") != "discovery":
            raise ValueError(
                "discovery campaign %s is absent from the operational registry" %
                campaign_id)
        campaign_file = self._regular_local_file(
            entry.get("campaign_file"), "discovery campaign file")
        candidate_root = self._regular_local_directory(
            entry.get("candidate_root"), "discovery candidate root")

        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import discovery_campaign as DISCOVERY
        raw = open(campaign_file, "rb").read()
        campaign = DISCOVERY.CANDIDATE._load_json_bytes(
            raw, "agent discovery campaign", allow_float=False)
        claim_registry_path = self._p(
            "prototype", "discovery_claim_registry.json")
        try:
            DISCOVERY.validate_campaign(
                campaign,
                root=candidate_root,
                repo=self.root,
                claim_registry_path=claim_registry_path)
        except jsonschema.ValidationError as exc:
            raise ValueError(
                "discovery campaign schema rejected: %s" % exc.message
            ) from exc

        body = campaign["body"]
        plan = body["obligation_plan"]
        allowed_claims = tuple(adapter.get("allowed_blocking_claims", ()))
        if allowed_claims and tuple(plan["blocking_claims"]) != allowed_claims:
            raise ValueError(
                "discovery adapter %s does not close claim scope %s" %
                (adapter_id, plan["blocking_claims"]))

        repository_binding = self._frozen_discovery_repository(
            body["code_snapshot"])
        snapshot = body["code_snapshot"]["commit_sha"]
        adapter_binding = self._frozen_implementation_binding(
            snapshot, adapter_id, adapter)
        input_binding = None
        input_role = adapter.get("input_artifact_role")
        input_path = None
        if input_role is not None:
            artifacts = entry.get("artifacts")
            if not isinstance(artifacts, dict):
                raise ValueError(
                    "discovery adapter input accounting is absent")
            input_path = self._regular_local_file(
                artifacts.get(input_role),
                "discovery %s artifact" % input_role)
            input_raw = open(input_path, "rb").read()
            input_binding = {
                "role": input_role,
                "byte_length": len(input_raw),
                "sha256": _sha256(input_raw),
            }
            if adapter.get("input_contract") == (
                    "verified-first-positive-result@v1"):
                import first_positive as FIRST_POSITIVE
                input_document = DISCOVERY.CANDIDATE._load_json_bytes(
                    input_raw, "agent first-positive input", allow_float=False)
                try:
                    FIRST_POSITIVE.validate_result(
                        input_document,
                        campaign_file,
                        root=candidate_root,
                        result_root=os.path.dirname(input_path),
                        repo=self.root)
                except jsonschema.ValidationError as exc:
                    raise ValueError(
                        "first-positive input schema rejected: %s" %
                        exc.message) from exc
                outcome = input_document["body"]["execution"]["outcome"]
                if outcome != "VERIFIED_POSITIVE":
                    raise ValueError(
                        "fresh replay/admission requires a verified-positive "
                        "result; unresolved proposal work remains open")
                input_binding.update({
                    "schema": input_document["schema"],
                    "record_id": input_document["result_id"],
                    "outcome": outcome,
                })
            elif adapter.get("input_contract") == (
                    "causal-discovery-positive-result@v1-candidate"):
                import causal_discovery_positive as CAUSAL_POSITIVE
                input_document = DISCOVERY.CANDIDATE._load_json_bytes(
                    input_raw, "agent causal-positive input",
                    allow_float=False)
                try:
                    CAUSAL_POSITIVE.validate_result(
                        input_document, campaign_file,
                        root=candidate_root,
                        result_root=os.path.dirname(input_path),
                        repo=self.root)
                except jsonschema.ValidationError as exc:
                    raise ValueError(
                        "causal-positive input schema rejected: %s" %
                        exc.message) from exc
                outcome = input_document["body"]["outcome"]
                if outcome != "VERIFIED_POSITIVE":
                    raise ValueError(
                        "causal independent replay requires a verified-positive "
                        "source result")
                input_binding.update({
                    "schema": input_document["schema"],
                    "record_id": input_document["result_id"],
                    "outcome": outcome,
                })

        plan_sha = _sha256(self._canonical_json(plan))
        candidate = body["candidate"]
        candidate_items = [candidate["candidate_record_id"]]
        source_firewall = body["source_firewall"]
        control_firewall = body["scientific_control_firewall"]
        claim_gate = {
            "schema": "main-agent-discovery-claim-gate@v1",
            "authority": "scheduling_only_no_verdict_no_writer",
            "action_role": self.kinds[directive["kind"]][
                "discovery_action_role"],
            "campaign": {
                "campaign_id": campaign["campaign_id"],
                "schema": campaign["schema"],
                "byte_length": len(raw),
                "sha256": _sha256(raw),
            },
            "code_snapshot": dict(body["code_snapshot"]),
            "repository_recheck": repository_binding,
            "candidate": {
                "candidate_record_id": candidate["candidate_record_id"],
                "envelope_sha256": candidate["file_sha256"],
            },
            # The exact compiler output is carried intact.  The agent layer
            # does not restate or reinterpret its profile DAG, obligations, or
            # completeness dispositions.
            "obligation_plan": plan,
            "obligation_plan_sha256": plan_sha,
            "scheduling_semantics": {
                "mandatory_scope":
                    "selected_claim_blocking_obligations_only",
                "outside_claim_and_optional_work":
                    "visible_but_not_promoted_to_mandatory",
                "proposal_miss": body["execution_policy"][
                    "proposal_miss_outcome"],
            },
            # The campaign owns the required runtime-attestation vocabulary.
            # The agent carries it exactly and later binds the validated
            # adapter observation; it neither invents nor interprets runtime
            # scientific status.
            "runtime_attestation": {
                "required_keys": list(body["execution_policy"][
                    "runtime_attestation_required"]),
            },
            "source_firewall": {
                "phase": adapter["source_phase"],
                "binding_sha256": _sha256(
                    self._canonical_json(source_firewall)),
                "variables": list(source_firewall["variables"]),
            },
            "scientific_control_firewall": {
                "binding_sha256": _sha256(
                    self._canonical_json(control_firewall)),
                "registry_controls": list(
                    control_firewall["registry_controls"]),
                "installed_controls": dict(
                    control_firewall["installed_controls"]),
            },
            "item_accounting": {
                "proposition": "one_frozen_candidate",
                "declared_item_count": 1,
                "items_sha256": _sha256(
                    self._canonical_json(candidate_items)),
                "adapter_input": input_binding,
            },
            "adapter": adapter_binding,
        }
        claim_gate["claim_gate_sha256"] = _sha256(
            self._canonical_json(claim_gate))
        _no_local_paths(claim_gate)
        _no_absolute_strings(claim_gate, "discovery_claim_gate")
        return {
            "campaign": campaign,
            "campaign_file": campaign_file,
            "candidate_root": candidate_root,
            "adapter": adapter,
            "input_path": input_path,
            "claim_gate": claim_gate,
        }

    def _ready_discovery_action(self, task, directive):
        try:
            self._discovery_action_context(directive)
        except (OSError, RunnerError, ValueError, TypeError) as exc:
            return False, "CONTROL_GUARD: %s" % exc
        return True, ""

    # -------------------------------------------------- scheduler

    def _ledger_file(self):
        """tasks/ledger.jsonl, or AUTOTQFT_LEDGER_DIR/ledger.jsonl when that
        TEST-ONLY override is set (trial drivers point it at the gitignored
        test_trials/ so test tasks never enter the canonical ledger)."""
        override = os.environ.get("AUTOTQFT_LEDGER_DIR", "").strip()
        if override:
            return os.path.join(override, "ledger.jsonl")
        return self._p("tasks", "ledger.jsonl")

    def _fold_ledger(self):
        path = self._ledger_file()
        tasks = {}
        if not os.path.exists(path):
            return tasks
        for line in open(path):
            line = line.strip()
            if not line:
                continue
            ev = json.loads(line)
            t = ev["task"]
            if ev["event"] == "create":
                tasks[t] = {"task": t, "title": ev["title"], "state": ev["state"],
                            "depends_on": ev.get("depends_on", []), "notes": [],
                            "created_seq": ev["seq"]}
                if ev.get("note"):
                    tasks[t]["notes"].append(ev["note"])
            elif ev["event"] == "state":
                tasks[t]["state"] = ev["state"]
                if ev.get("note"):
                    tasks[t]["notes"].append(ev["note"])
            elif ev["event"] == "note":
                tasks[t]["notes"].append(ev["note"])
        return tasks

    def _directive(self, task):
        """(directive|None, reason).  Latest exec: note wins; malformed is VISIBLE."""
        for note in reversed(task["notes"]):
            if not note.startswith(EXEC_PREFIX):
                continue
            try:
                d = json.loads(note[len(EXEC_PREFIX):])
            except ValueError as e:
                return None, "BAD_DIRECTIVE: not JSON (%s)" % e
            if d.get("kind") not in self.kinds:
                return None, "BAD_DIRECTIVE: unknown kind %r" % d.get("kind")
            return d, None
        return None, "no exec directive"

    def eligible(self):
        """([(task, directive)] in create order, [(task_id, reason)] visible skips)."""
        tasks = self._fold_ledger()
        picks, skips = [], []
        for t in tasks.values():
            if t["state"] != "queued":
                continue
            d, reason = self._directive(t)
            if d is None:
                if reason != "no exec directive":     # plain human tasks aren't "skips"
                    skips.append((t["task"], reason))
                continue
            unmet = [x for x in t["depends_on"]
                     if tasks.get(x, {}).get("state") not in ("done", "superseded")]
            if unmet:
                skips.append((t["task"], "unmet deps: %s" % ",".join(unmet)))
                continue
            ready = self.kinds[d["kind"]].get("ready")
            if ready is not None:
                ok, reason = ready(t, d)
                if not ok:                    # WAITING: visible, no lease, no attempt
                    skips.append((t["task"], reason))
                    continue
            picks.append((t["created_seq"], t, d))
        picks.sort(key=lambda x: x[0])
        return [(t, d) for _, t, d in picks], skips

    # ------------------------------------------ strategic main-agent control

    @staticmethod
    def _canonical_json(doc):
        return json.dumps(
            doc, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True).encode()

    @staticmethod
    def _pretty_json(doc):
        return (
            json.dumps(
                doc, indent=1, sort_keys=True, ensure_ascii=True) +
            "\n"
        ).encode()

    def _profile_capability(self, profile):
        """Return the exact registered capability surface for one worker.

        The descriptor, prompt body, and generated generic surface are all
        bound.  The action may only echo this record; it cannot add tools,
        verbs, writable trees, or a different profile.
        """
        descriptor_rel = "harness/profiles/%s.json" % profile
        descriptor_path = self._p(*descriptor_rel.split("/"))
        descriptor_bytes = open(descriptor_path, "rb").read()
        descriptor = json.loads(descriptor_bytes)
        if (
            descriptor.get("schema") != "harness-profile@v1" or
            descriptor.get("name") != profile
        ):
            raise ValueError(
                "registered profile %s has an invalid descriptor" % profile)
        body_rel = "harness/profiles/%s" % descriptor.get("body", "")
        body_rel = self._repo_rel(body_rel)
        generated_rel = "harness/generated/%s.system.md" % profile
        body_bytes = open(self._p(*body_rel.split("/")), "rb").read()
        generated_bytes = open(
            self._p(*generated_rel.split("/")), "rb").read()
        digest = _sha256(
            b"profile\0" + descriptor_bytes +
            b"\0body\0" + body_bytes +
            b"\0generated\0" + generated_bytes)
        return {
            "profile": profile,
            "surface": descriptor.get("surface"),
            "tools": descriptor.get("tools"),
            "verbs": descriptor.get("verbs"),
            "writable": descriptor.get("writable"),
            "capability_sha256": digest,
        }

    def _control_surface_sha256(self):
        """Bind the code and contracts that construct/adjudicate a nomination."""
        paths = (
            os.path.abspath(__file__),
            self._p("prototype", "main_agent_contracts.py"),
            self._p(
                "harness", "contracts",
                "main-agent-action.v1.schema.json"),
            self._p("harness", "profiles", "main-agent.json"),
            self._p("harness", "profiles", "main-agent.md"),
            self._p(
                "harness", "generated",
                "main-agent.system.md"),
        )
        pieces = []
        for path in paths:
            with open(path, "rb") as handle:
                data = handle.read()
            pieces.extend(
                (os.path.basename(path).encode(), b"\0", data, b"\0"))
        return _sha256(b"".join(pieces))

    def _ruleset_state(self):
        rel = "kb/registry/profiles.json"
        path = self._p(*rel.split("/"))
        try:
            raw = open(path, "rb").read()
            doc = json.loads(raw)
            current = doc.get("current")
            if (
                not isinstance(current, str) or not current or
                current not in doc.get("rulesets", {})
            ):
                raise ValueError("registry has no current ruleset")
            return {
                "available": True,
                "current": current,
                "registry": rel,
                "registry_sha256": _sha256(raw),
            }
        except (OSError, ValueError, TypeError):
            return {
                "available": False,
                "current": None,
                "registry": rel,
                "registry_sha256": None,
            }

    def _coverage_state(self):
        """Small typed view of the complete mechanical coverage audit.

        The full audit stays at the machine-local output path.  The persisted
        state records only its portable digest and closure-relevant fields.
        An unavailable audit blocks closure actions but not repair work.
        """
        os.makedirs(self.work, exist_ok=True)
        out = os.path.join(self.work, "main_agent_coverage.json")
        try:
            if os.path.exists(out):
                os.remove(out)
            result = subprocess.run(
                [
                    sys.executable,
                    self._p("prototype", "coverage_audit.py"),
                    "--json", out,
                ],
                capture_output=True, text=True, cwd=self.root,
                timeout=300)
            if not os.path.isfile(out):
                raise OSError(
                    "coverage audit produced no machine-readable artifact")
            raw = open(out, "rb").read()
            doc = json.loads(raw)
            return {
                "available": True,
                "accounting_green": bool(
                    doc.get("accounting_green", doc.get("green"))),
                "audited_scope_complete": bool(
                    doc.get("audited_scope_complete", False)),
                "leaks_total": doc.get("leaks_total"),
                "deferred_total": doc.get("deferred_total"),
                "audit_sha256": _sha256(raw),
                "process_exit": result.returncode,
            }
        except (
            OSError, ValueError, TypeError, subprocess.TimeoutExpired
        ):
            return {
                "available": False,
                "accounting_green": False,
                "audited_scope_complete": False,
                "leaks_total": None,
                "deferred_total": None,
                "audit_sha256": None,
                "process_exit": None,
            }

    def _campaign_binding(self, campaign_id, campaign):
        """Portable frozen identity for a registry campaign.

        Machine-local run/snapshot paths never enter the state.  The recorded
        Git OID must resolve to a commit.  When a campaign has a committed
        manifest, the extracted frozen copy must equal that commit's bytes.
        """
        snapshot = campaign.get("snapshot")
        if (
            not isinstance(snapshot, str) or
            not _GIT_OID.fullmatch(snapshot) or
            self._git(
                "cat-file", "-e", snapshot + "^{commit}",
                check=False).returncode != 0
        ):
            raise ValueError(
                "campaign %s lacks a resolvable frozen Git snapshot" %
                campaign_id)
        items = campaign.get("items")
        item_count = campaign.get("n_items")
        if (
            not isinstance(items, list) or
            not isinstance(item_count, int) or
            isinstance(item_count, bool) or
            item_count < 0 or
            len(items) != item_count
        ):
            raise ValueError(
                "campaign %s lacks exact registry-item accounting" %
                campaign_id)
        items_sha256 = _sha256(self._canonical_json(items))
        run_summary = {
            "present": False,
            "sha256": None,
            "declared_items": None,
            "rows": None,
            "complete": False,
        }
        run_dir = campaign.get("run_dir")
        if isinstance(run_dir, str):
            summary_path = os.path.join(run_dir, "run_summary.json")
            if os.path.isfile(summary_path) and not os.path.islink(summary_path):
                summary_raw = open(summary_path, "rb").read()
                summary_doc = json.loads(summary_raw)
                rows = summary_doc.get("rows")
                if not isinstance(rows, list) or len(rows) > item_count:
                    raise ValueError(
                        "campaign %s has malformed current item accounting" %
                        campaign_id)
                declared = summary_doc.get("n_specs", item_count)
                if (
                    not isinstance(declared, int) or
                    isinstance(declared, bool) or
                    declared != item_count
                ):
                    raise ValueError(
                        "campaign %s run summary disagrees with its registry "
                        "manifest" % campaign_id)
                run_summary = {
                    "present": True,
                    "sha256": _sha256(summary_raw),
                    "declared_items": declared,
                    "rows": len(rows),
                    "complete": len(rows) == item_count,
                }

        manifest = None
        manifest_rel = campaign.get("manifest_rel")
        if campaign.get("kind") == "nocat" and manifest_rel is None:
            raise ValueError(
                "campaign %s NOCAT accounting lacks its committed manifest" %
                campaign_id)
        if manifest_rel is not None:
            manifest_rel = self._repo_rel(manifest_rel)
            committed = subprocess.run(
                [
                    "git", "-C", self.root, "show",
                    snapshot + ":" + manifest_rel,
                ],
                capture_output=True)
            snap_dir = campaign.get("snap_dir")
            frozen_path = (
                os.path.join(snap_dir, *manifest_rel.split("/"))
                if isinstance(snap_dir, str) else None)
            if (
                committed.returncode != 0 or
                not frozen_path or
                os.path.islink(frozen_path) or
                not os.path.isfile(frozen_path)
            ):
                raise ValueError(
                    "campaign %s frozen manifest is unavailable" %
                    campaign_id)
            frozen = open(frozen_path, "rb").read()
            if committed.stdout != frozen:
                raise ValueError(
                    "campaign %s frozen manifest differs from its Git snapshot" %
                    campaign_id)
            manifest = {
                "path": manifest_rel,
                "sha256": _sha256(frozen),
            }
        binding = {
            "campaign": campaign_id,
            "kind": campaign.get("kind"),
            "snapshot": snapshot,
            "snapshot_verified": True,
            "manifest": manifest,
            "accounting": {
                "source": (
                    "committed_manifest_plus_registry_items"
                    if manifest is not None else
                    "registry_items"),
                "item_count": item_count,
                "items_sha256": items_sha256,
                "current_run_summary": run_summary,
            },
            "operational": {
                "budget_s": campaign.get("budget"),
                "jobs": campaign.get("jobs"),
                "mem_envelope_gb": campaign.get(
                    "mem_envelope_gb"),
            },
        }
        _no_local_paths(binding)
        return binding

    def _source_mode(self, directive, campaign):
        explicit = directive.get("params", {}).get("source_mode")
        if explicit is not None and explicit not in _SOURCE_MODES:
            raise ValueError(
                "source_mode must be one of %s" % (_SOURCE_MODES,))
        if campaign is not None and campaign.get("kind") == "production":
            if explicit not in (None, "blind_production"):
                raise ValueError(
                    "a production campaign cannot override blind source mode")
            return "blind_production"
        if explicit is not None:
            return explicit
        kind = directive["kind"]
        if kind in (
            "campaign-retry-wave", "campaign-next-wave",
            "harvest-validate", "wall-digest", "knife-trial",
            "harvest-commit", "algorithm-proposal",
        ):
            return "operational_evidence"
        if kind.startswith("audit-"):
            return "repository_only"
        return "proposal_only"

    def _strategic_action_record(
            self, task, directive, coverage, external_present,
            campaign_registry):
        """Construct one action the controller may only select, never alter."""
        _no_local_paths(directive)
        _no_absolute_strings(directive, "directive")
        kind = self.kinds[directive["kind"]]
        profile = self._profile_capability(kind["profile"])
        registered_tools = list(kind.get("tools", ()))
        if (
            kind.get("executor") != "verb" and
            set(registered_tools) - set(profile.get("tools") or [])
        ):
            raise ValueError(
                "kind %s requests tools outside profile %s" %
                (directive["kind"], kind["profile"]))
        campaign = None
        campaign_id = directive.get("params", {}).get("campaign")
        if campaign_id is not None:
            if not isinstance(campaign_id, str) or not campaign_id:
                raise ValueError("campaign id must be a non-empty string")
            campaign = campaign_registry.get(campaign_id)
            if campaign is None:
                raise ValueError(
                    "campaign %s is absent from the operational registry" %
                    campaign_id)
        discovery_context = (
            self._discovery_action_context(directive)
            if kind.get("discovery_action_role") else None)
        claim_gate = (
            discovery_context["claim_gate"]
            if discovery_context is not None else {
                "schema": "main-agent-claim-gate@v1",
                "mode": "not_applicable",
                "mandatory_scope": "registered_action_postconditions",
            })
        source_mode = self._source_mode(directive, campaign)
        if source_mode == "blind_production" and external_present:
            raise ValueError(
                "SOURCE_FIREWALL: blind production has external variables set: %s" %
                ",".join(external_present))
        if source_mode == "blind_production" and kind.get("sandbox", {}).get("workspace"):
            raise ValueError(
                "SOURCE_FIREWALL: blind production cannot use a persistent workspace")
        if (
            directive["kind"] in _CLOSURE_KINDS and
            not coverage["available"]
        ):
            raise ValueError(
                "COVERAGE_GUARD: the mechanical coverage audit is unavailable")
        if (
            directive["kind"] in _CLOSURE_KINDS and
            not coverage["accounting_green"]
        ):
            raise ValueError(
                "COVERAGE_GUARD: accounting is red; closure action is ineligible")
        if (
            directive["kind"] in _CLOSURE_KINDS and
            not coverage["audited_scope_complete"] and
            not (
                directive["kind"] == "harvest-validate" and
                directive.get("params", {}).get(
                    "allow_partial_checkpoint") is True
            )
        ):
            raise ValueError(
                "COVERAGE_GUARD: audited scope is incomplete; strict closure "
                "action is ineligible")

        is_verb = kind.get("executor") == "verb"
        if discovery_context is not None:
            campaign_binding = {
                "campaign": campaign_id,
                "kind": "discovery",
                "snapshot": claim_gate["code_snapshot"]["commit_sha"],
                "snapshot_verified": True,
                "manifest": {
                    "schema": claim_gate["campaign"]["schema"],
                    "sha256": claim_gate["campaign"]["sha256"],
                },
                "accounting": claim_gate["item_accounting"],
            }
        else:
            campaign_binding = (
                self._campaign_binding(campaign_id, campaign)
                if campaign is not None else None)
        if (
            directive["kind"] in _CLOSURE_KINDS and
            campaign_binding is not None and
            not campaign_binding["accounting"][
                "current_run_summary"]["complete"]
        ):
            raise ValueError(
                "MANIFEST_GUARD: closure requires a complete current "
                "run-summary partition")
        record = {
            "task": task["task"],
            "title": task["title"],
            "created_seq": task["created_seq"],
            "depends_on": list(task["depends_on"]),
            "kind": directive["kind"],
            "params": directive.get("params", {}),
            "directive_sha256": _sha256(
                self._canonical_json(directive)),
            "execution_mode": (
                "mechanical" if is_verb else "registered_worker"),
            "profile": profile["profile"],
            "capability_sha256": profile["capability_sha256"],
            "capabilities": {
                "tools": profile["tools"],
                "verbs": profile["verbs"],
                "writable": profile["writable"],
            },
            "delegation_depth": 0 if is_verb else 1,
            "source_mode": source_mode,
            "campaign": campaign_binding,
            "claim_gate": claim_gate,
            "postcondition_owner": (
                "registered per-kind mechanical adjudicator"),
        }
        fingerprint = _sha256(self._canonical_json(record))
        record["action_fingerprint"] = fingerprint
        _no_local_paths(record)
        _no_absolute_strings(record, "eligible_action")
        return record

    def main_agent_state(self):
        """Return the complete typed state from which one action may be nominated."""
        picks, base_skips = self.eligible()
        coverage = self._coverage_state()
        campaign_registry = self._registry().get("campaigns", {})
        if not isinstance(campaign_registry, dict):
            raise ValueError(
                "operational campaign registry must contain an object")
        external_present = sorted(
            name for name in _EXTERNAL_SOURCE_VARS
            if os.environ.get(name, "").strip())
        actions, skips = [], [
            {"task": task, "reason": reason}
            for task, reason in base_skips
        ]
        for task, directive in picks:
            try:
                actions.append(
                    self._strategic_action_record(
                        task, directive, coverage, external_present,
                        campaign_registry))
            except (OSError, RunnerError, ValueError, TypeError) as exc:
                skips.append({
                    "task": task["task"],
                    "reason": "CONTROL_GUARD: " + str(exc),
                })
        ledger_path = self._ledger_file()
        ledger_raw = (
            open(ledger_path, "rb").read()
            if os.path.isfile(ledger_path) else b"")
        head = self._git("rev-parse", "HEAD").stdout.strip()
        state = {
            "schema": "main-agent-state@v1",
            "repository": {
                "head": head,
                "ledger_sha256": _sha256(ledger_raw),
                "control_surface_sha256":
                    self._control_surface_sha256(),
                "ruleset": self._ruleset_state(),
            },
            "coverage": coverage,
            "source_firewall": {
                "checked_variables": list(_EXTERNAL_SOURCE_VARS),
                "external_variables_present": external_present,
                "blind_production_eligible": not external_present,
            },
            "eligible_actions": actions,
            "visible_skips": skips,
            "fallback": {
                "policy": "creation_order_fifo",
                "action_fingerprint": (
                    actions[0]["action_fingerprint"]
                    if actions else None),
            },
            "authority": {
                "main_agent_role": "nomination_only",
                "scientific_admission":
                    "registered_mechanical_postconditions",
                "canonical_state_advance": "committed_writers_only",
                "maximum_delegation_depth": 1,
            },
        }
        _no_local_paths(state)
        _no_absolute_strings(state, "main_agent_state")
        return state

    def _prompt_main_agent(self, state, state_rel, state_sha):
        schema = open(self._p(
            "harness", "contracts",
            "main-agent-action.v1.schema.json")).read()
        example = open(self._p(
            "harness", "contracts", "examples",
            "fifo.main-agent-action.json")).read()
        return "\n".join([
            "Select exactly one action from the typed state below.",
            "",
            "State artifact: %s" % state_rel,
            "State SHA-256: %s" % state_sha,
            "",
            "Copy every nomination field from one eligible action exactly.",
            "Set selection_source to main_agent. The deterministic kernel will",
            "reject a stale state, a changed fingerprint, a new capability, or",
            "any scientific/canonical authority claim.",
            "For a discovery action, its claim_gate is part of that fingerprint.",
            "Treat only obligation_plan.blocking_lanes as mandatory. Optional",
            "enrichment and retained census/genesis work remain nonblocking for",
            "that action; their scientific obligations are preserved under their",
            "own claim gates.",
            "",
            "Typed eligible state:",
            json.dumps(state, indent=1, sort_keys=True),
            "",
            "Contract schema:",
            schema,
            "",
            "Shape-only example (replace every state/action binding):",
            example,
            "",
            "Output ONLY the JSON document.",
        ])

    def _adjudicate_main_agent_action(
            self, text, state, state_rel, state_sha):
        doc = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from main_agent_contracts import validate_main_agent_action
        validate_main_agent_action(doc)
        if doc["selection_source"] != "main_agent":
            raise ValueError(
                "a controller session must use selection_source=main_agent")
        if doc["state"] != {
            "artifact": state_rel,
            "sha256": state_sha,
        }:
            raise ValueError(
                "main-agent action does not bind the supplied state artifact")
        matches = [
            action for action in state["eligible_actions"]
            if action["action_fingerprint"] ==
            doc["nomination"]["action_fingerprint"]
        ]
        if len(matches) != 1:
            raise ValueError(
                "nominated action fingerprint is not uniquely eligible")
        action = matches[0]
        expected = {
            key: action[key]
            for key in (
                "task", "kind", "action_fingerprint",
                "execution_mode", "profile", "capability_sha256",
                "delegation_depth",
            )
        }
        if doc["nomination"] != expected:
            raise ValueError(
                "nomination fields differ from the bound eligible action")
        return doc, action

    @staticmethod
    def _fallback_action(state, state_rel, state_sha, reason):
        fingerprint = state["fallback"]["action_fingerprint"]
        matches = [
            action for action in state["eligible_actions"]
            if action["action_fingerprint"] == fingerprint
        ]
        if len(matches) != 1:
            return None, None
        action = matches[0]
        doc = {
            "schema": "main-agent-action@v1",
            "decision": "fifo-fallback",
            "selection_source": "deterministic_fifo_fallback",
            "state": {
                "artifact": state_rel,
                "sha256": state_sha,
            },
            "nomination": {
                key: action[key]
                for key in (
                    "task", "kind", "action_fingerprint",
                    "execution_mode", "profile",
                    "capability_sha256", "delegation_depth",
                )
            },
            "rationale": {
                "objective":
                    "Preserve progress through the deterministic eligible queue.",
                "evidence": [
                    "The controller did not produce a current valid nomination.",
                    "The typed state designates this action as the FIFO fallback.",
                ],
                "expected_progress":
                    "Execute one already-eligible action under its registered "
                    "mechanical postconditions.",
                "open_obligations":
                    "Controller failure has no scientific meaning and retires "
                    "no task; fallback reason: %s" % reason,
            },
            "authority": {
                "scientific_verdict": False,
                "agent_direct_canonical_write": False,
                "rule_evolution": False,
                "source_firewall": "kernel_rechecked",
                "admission_authority":
                    "mechanical_postconditions_only",
            },
        }
        return doc, action

    # -------------------------------------------------- supervision (increment 2)

    def _failed_attempts(self, task):
        return sum(1 for n in task["notes"] if _FAIL_NOTE.match(n))

    def gate(self):
        """The async human-gate queue: blocked tasks, for the lead, loop never waits."""
        return sorted((t for t in self._fold_ledger().values()
                       if t["state"] == "blocked"), key=lambda t: t["created_seq"])

    def reclaim(self, ttl_s=7200):
        """Return stale agent leases (in_progress, lease note older than ttl) to queued."""
        reclaimed = []
        for t in self._fold_ledger().values():
            if t["state"] != "in_progress" or not t["notes"]:
                continue
            m = _LEASE_NOTE.match(t["notes"][-1])
            if m and time.time() - int(m.group(2)) > ttl_s:
                self._ledger_cli("set", t["task"], "queued", "--note",
                                 "stale agent lease reclaimed (run %s)" % m.group(1))
                reclaimed.append(t["task"])
        return reclaimed

    # ----------------------------- task kind: experimental structured ansatz

    @staticmethod
    def _structured_ansatz_arm(directive):
        params = directive.get("params")
        if (
                not isinstance(params, dict) or
                set(params) != {"arm"} or
                params["arm"] not in {
                    "context_free", "literature_informed"}):
            raise ValueError(
                "structured-ansatz experiment requires exactly one fixed arm")
        return params["arm"]

    def _ready_structured_ansatz_experiment(self, task, directive):
        del task
        try:
            self._structured_ansatz_arm(directive)
        except ValueError as exc:
            return False, "BAD_DIRECTIVE: %s" % exc
        return True, ""

    def _prompt_structured_ansatz_experiment(self, task, directive, kind):
        del kind
        arm = self._structured_ansatz_arm(directive)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import literature_proposal_context as literature
        response_schema = open(self._p(
            "prototype", "schemas",
            "theory_structured_ansatz_proposal_response_v1_candidate.schema.json"
        )).read()
        ansatz_schema = open(self._p(
            "prototype", "schemas",
            "structured_based_ring_ansatz_v1_candidate.schema.json"
        )).read()
        if arm == "context_free":
            context_block = "NO LITERATURE PROPOSAL CONTEXT PROVIDED"
        else:
            context_path = self._p(
                *_STRUCTURED_PROPOSAL_CONTEXT.split(os.sep))
            context, _context_raw = literature.load_context(context_path)
            context_block = literature.render_prompt_context(context)
        return "\n".join([
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "BOUNDED SOURCE-BLIND STRUCTURED-ANSATZ EXPERIMENT",
            "Experiment key: " + _STRUCTURED_PROPOSAL_EXPERIMENT_KEY,
            "Arm: " + arm,
            "Producer ruleset: " + _STRUCTURED_PROPOSAL_RULESET,
            "",
            "Emit exactly two complete sparse structured fusion-tensor ansatzes,",
            "in order: one rank four, then one rank five.  Every nonzero",
            "multiplicity must be one.  Use coefficient ring Z and declare all",
            "labels, the unit label, and every nonzero N coefficient.",
            "Do not emit F or R coordinates.  Do not claim based-ring validity,",
            "category existence, equivalence, novelty, or completeness.",
            "The exactifier may reject either proposal; that is a valid experiment",
            "outcome.  Exact external-database rows, prior product entries, and",
            "post-freeze comparison answers are unavailable.",
            "",
            context_block,
            "",
            "The outer response schema:",
            response_schema,
            "",
            "The nested ansatz schema:",
            ansatz_schema,
            "",
            "Output exactly one JSON document and no surrounding prose.",
        ])

    def _adjudicate_structured_ansatz_experiment(
            self, text, kind, directive=None):
        del kind
        arm = self._structured_ansatz_arm(directive or {})
        document = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import theory_structured_ansatz_proposal_response as response
        response.validate(
            document,
            experiment_key=_STRUCTURED_PROPOSAL_EXPERIMENT_KEY,
            arm=arm,
            producer_ruleset=_STRUCTURED_PROPOSAL_RULESET)
        return document, (
            "theory_structured_ansatz_proposal_response.validate")

    # ------------------------- task kind: experimental symmetry parameter

    @staticmethod
    def _symmetry_parameter_arm(directive):
        params = directive.get("params")
        if (
                not isinstance(params, dict) or
                set(params) != {"arm"} or
                params["arm"] != "llm_guided"):
            raise ValueError(
                "symmetry-parameter experiment requires the fixed LLM arm")
        return params["arm"]

    def _ready_symmetry_parameter_experiment(self, task, directive):
        del task
        try:
            self._symmetry_parameter_arm(directive)
        except ValueError as exc:
            return False, "BAD_DIRECTIVE: %s" % exc
        return True, ""

    def _prompt_symmetry_parameter_experiment(self, task, directive, kind):
        del kind
        arm = self._symmetry_parameter_arm(directive)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from autotqft.search import pointed_bicharacter as constructor
        response_schema = open(self._p(
            "prototype", "schemas",
            "theory_symmetry_pointed_bicharacter_proposal_response_v1_"
            "candidate.schema.json")).read()
        stratum = constructor.stratum_document()
        return "\n".join([
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "BOUNDED SOURCE-BLIND V4 SYMMETRY-PARAMETER EXPERIMENT",
            "Experiment key: " + _SYMMETRY_PARAMETER_EXPERIMENT_KEY,
            "Arm: " + arm,
            "Producer ruleset: " + _SYMMETRY_PARAMETER_RULESET,
            "",
            "Select exactly four proposal slots from the frozen finite stratum",
            "below. A matrix code lists m00,m01,m10,m11 for a two-by-two",
            "matrix M over F2. The deterministic downstream constructor uses",
            "R(a,b)=(-1)^(a^T M b) and the trivial associator. Repeated codes",
            "are permitted but remain repeated proposal slots in the measured",
            "denominator. Choose parameters that you hypothesize will maximize",
            "distinct complete braided-category identities per four slots.",
            "",
            "Do not emit N, F, or R coordinates. Do not claim category validity,",
            "equivalence, novelty, family coverage, or completeness. Exact",
            "external-database rows, prior product entries, and post-freeze",
            "comparison answers are unavailable. You have no tools or feedback.",
            "",
            "Frozen constructor stratum:",
            json.dumps(stratum, indent=1, sort_keys=True),
            "",
            "Response schema:",
            response_schema,
            "",
            "Output exactly one JSON document and no surrounding prose.",
        ])

    def _adjudicate_symmetry_parameter_experiment(
            self, text, kind, directive=None):
        del kind
        self._symmetry_parameter_arm(directive or {})
        document = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from autotqft.search import pointed_bicharacter_response as response
        response.validate(document)
        return document, (
            "autotqft.search.pointed_bicharacter_response.validate")

    # -------------------------------------------------- task kind: propose-lattice-model

    def _prompt_lattice_model(self, task, directive, kind):
        schema = open(self._p("harness", "contracts",
                              "lattice-model.v1.schema.json")).read()
        example = open(self._p("harness", "contracts", "examples",
                               "toric_code.lattice-model.json")).read()
        params = directive.get("params", {})
        return "\n".join([
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "Parameters:",
            json.dumps(params, indent=1, sort_keys=True),
            "",
            "Emit exactly ONE lattice-model@v1 JSON document for the target above.",
            "Requirements (the validator, not you, decides):",
            "- conform to the lattice-model@v1 contract; spatial dimension 2 only;",
            "- every term's coupling name declared in `couplings`;",
            "- operator strings and selectors are opaque notation, but be conventional",
            "  and self-explanatory (as in the example);",
            "- symmetries go in `symmetries_nominated` -- nominations only;",
            "- `provenance.trail` must record your actual search trail: what you",
            "  considered, why this construction, expected correspondence;",
            "- English only; no absolute filesystem paths; no personal information.",
            "",
            "The contract schema:",
            schema,
            "",
            "A committed reference example:",
            example,
            "",
            "Output ONLY the JSON document (no prose before or after).",
        ])

    def _adjudicate_lattice_model(self, text, kind, directive=None):
        doc = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from lattice_contracts import validate_lattice_model
        validate_lattice_model(doc)                    # ValueError -> REJECTED_CONTRACT
        return doc, "lattice_contracts.validate_lattice_model"

    # -------------------------------------------------- task kinds: audits

    def _prompt_audit(self, task, directive, kind):
        schema = open(self._p("harness", "contracts",
                              "audit-report.v1.schema.json")).read()
        example = open(self._p("harness", "contracts", "examples",
                               "claims_audit.audit-report.json")).read()
        params = directive.get("params", {})
        return "\n".join([
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "Parameters:",
            json.dumps(params, indent=1, sort_keys=True),
            "",
            "Run the audit your profile mandates, from the repository root, using ONLY",
            "your allowed read-only tools.  Then output exactly ONE audit-report@v1",
            "JSON document with `audit` = %r." % kind["audit"],
            "Requirements (the validator, not you, decides):",
            "- verdict_scope is the literal 'advisory' -- you report evidence, you",
            "  never adjudicate;",
            "- every finding carries claim / observed / evidence, and the evidence",
            "  must name the exact command, file or path so any harness can replay it;",
            "- an empty findings list IS a valid (clean) report -- never invent",
            "  findings to look useful;",
            "- `provenance.trail` records what you checked and how;",
            "- English only; no absolute filesystem paths; no personal information.",
            "",
            "The contract schema:",
            schema,
            "",
            "A committed reference example (shape only, not real findings):",
            example,
            "",
            "End your session by outputting ONLY the JSON document (no prose after).",
        ])

    def _adjudicate_report(self, text, kind, directive=None):
        doc = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from report_contracts import validate_audit_report
        validate_audit_report(doc)                     # ValueError -> REJECTED_CONTRACT
        if doc["audit"] != kind["audit"]:
            raise ValueError("report audit=%r but the task's kind mandates %r"
                             % (doc["audit"], kind["audit"]))
        return doc, "report_contracts.validate_audit_report"

    # ------------------------------------------- task kind: algorithm proposal

    def _prompt_algorithm_proposal(self, task, directive, kind):
        schema = open(self._p(
            "harness", "contracts",
            "algorithm-proposal.v1.schema.json")).read()
        example = open(self._p(
            "harness", "contracts", "examples",
            "w1.algorithm-proposal.json")).read()
        params = directive.get("params", {})
        digest = params.get("digest_artifact")
        return "\n".join([
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "Parameters:",
            json.dumps(params, indent=1, sort_keys=True),
            "",
            "Read the mechanical wall digest at %r and the exact code paths it"
            % digest,
            "names. Emit exactly ONE algorithm-proposal@v1 JSON document.",
            "Requirements enforced by the validator:",
            "- verdict_scope is advisory; this is an experiment proposal, not a result;",
            "- use only a certificate-producing accelerator with existing exact replay",
            "  or an untrusted proposer behind the existing exact verifier;",
            "- preserve the proposition, exact fallback, and nonterminal miss semantics;",
            "- include known-good, negative, and frontier controls plus a mandatory",
            "  falsifier and explicit time/space/thread expectations;",
            "- label every new certificate form as rule evolution;",
            "- English only; no absolute filesystem paths or personal information.",
            "",
            "The contract schema:",
            schema,
            "",
            "A reference example (shape only):",
            example,
            "",
            "Output ONLY the JSON document.",
        ])

    def _adjudicate_algorithm_proposal(self, text, kind, directive=None):
        doc = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from algorithm_contracts import validate_algorithm_proposal
        validate_algorithm_proposal(doc)
        expected = (directive or {}).get("params", {}).get("digest_artifact")
        if expected and doc["wall"]["digest_artifact"] != expected:
            raise ValueError(
                "algorithm proposal cites %r but its task binds %r" %
                (doc["wall"]["digest_artifact"], expected))
        wall_ids = (directive or {}).get("params", {}).get("wall_ids")
        if (
            wall_ids is not None and
            doc["wall"]["wall_id"] not in wall_ids
        ):
            raise ValueError(
                "algorithm proposal wall %r is not in its bound digest set %r" %
                (doc["wall"]["wall_id"], wall_ids))
        return doc, "algorithm_contracts.validate_algorithm_proposal"

    # -------------------------------------- task kinds: theory-reproduction trials

    def _prompt_theory_reproduction(self, task, directive, kind):
        """Ask a session to reconstruct a named category's exact N/F/R data.

        The prompt states the full braided presentation contract verbatim (from
        verify_based_ring's required fields and the F/R convention blocks of the
        pentagon and hexagon checkers).  It never names or hints at a committed
        fixture.  A prior DISPROVED verdict, recorded as a TRIAL-VERDICT line in
        a fail note, is echoed back so the session can correct."""
        target = directive.get("params", {}).get("target")
        description = _TRIAL_TARGETS.get(target)
        if description is None:
            raise ValueError(
                "unknown theory-reproduction target %r (known: %s)" %
                (target, ", ".join(sorted(_TRIAL_TARGETS))))
        lines = [
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "Reproduce %s." % description,
            "",
            "Emit EXACTLY ONE JSON document and nothing else: the exact algebraic",
            "presentation of this braided fusion category.  The committed exact",
            "verifier, not you, decides; PROVED is the only acceptance.",
            "",
            "Document contract:",
            '- "schema_version": "BraidedFusionCategoryPresentationSpec@v1-draft";',
            '- "convention_version": "autotqft-braided-conventions@v0-draft";',
            '- "basis_labels": list of distinct non-empty object labels, none',
            "  containing the '|' delimiter;",
            '- "unit_label": the tensor unit, one of basis_labels;',
            '- "dual": a total map from each label to its dual label;',
            '- "fusion_coefficients": list of {"a","b","c","n"} where the positive',
            "  integer n is the multiplicity of c in a x b (omit zero channels);",
            '- "f_symbols": map "a|b|c|d|e|f" -> exact expression STRING, the',
            "  associator matrix element [F^{abc}_d]_{ef} reassociating (ab)c -> d",
            "  through e in a*b into a(bc) -> d through f in b*c; list every",
            "  all-non-unit allowed channel; unit-leg symbols take the standard",
            "  gauge value and are omitted;",
            '- "r_symbols": map "a|b|c" -> exact expression STRING, R^{ab}_c the',
            "  braiding eigenvalue of a over b in fusion channel c (c in a x b);",
            "  a unit-leg R is 1 and is omitted.",
            "",
            "Every F- and R-symbol value is an EXACT algebraic expression string",
            '(for example "sqrt(2)/2", "exp(-I*pi/8)", "-1", "-I").  Use NO',
            "floating-point numbers anywhere in the document.",
            "",
            "Output ONLY the JSON document (no prose before or after).",
        ]
        feedback = None
        for note in task.get("notes", []):
            index = note.find("TRIAL-VERDICT:")
            if index >= 0:
                feedback = note[index:]
        if feedback:
            lines += [
                "",
                "Your previous attempt failed verification:",
                feedback,
                "Correct the exact data so every equation holds.",
            ]
        return "\n".join(lines)

    def _adjudicate_theory_reproduction(self, text, kind, directive=None):
        """Run the exact based-ring -> pentagon -> hexagon checker ladder.

        The adjudicator inspects no mathematical content itself: the committed
        checkers issue the verdict (constitution rule 8).  Any non-PROVED rung
        raises a single-line TRIAL-VERDICT ValueError so step() maps it to
        REJECTED_CONTRACT and the compact verdict survives into the fail note."""
        spec = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import verify_based_ring
        import verify_fusion_category
        import verify_braided
        target = (directive or {}).get("params", {}).get("target")
        result = None
        for checker in (verify_based_ring, verify_fusion_category, verify_braided):
            result = checker.check(spec)
            if result["outcome"] != "PROVED":
                break
        if result["outcome"] != "PROVED":
            raise ValueError(
                "TRIAL-VERDICT: %s %s %s: %s" % (
                    result["outcome"], result["checker"], result["predicate"],
                    (result["detail"] or "")[:200]))
        wrapper = {
            "schema": "theory-reproduction-trial@v1",
            "target": target,
            "claim_profile": "braided",
            "spec": spec,
            "verifier": {
                "outcome": "PROVED",
                "checker": result["checker"],
                "profile": result["profile"],
            },
        }
        return wrapper, "verify_braided.check"

    # ---------------------- claim-gated discovery verbs (no controller verdict)

    def _discovery_source_blind_environment(self, context):
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import discovery_campaign as DISCOVERY
        environment = DISCOVERY.source_blind_environment(
            context["campaign"],
            os.environ,
            root=context["candidate_root"],
            repo=self.root)
        gate = context["claim_gate"]
        forbidden = set(gate["source_firewall"]["variables"]) | set(
            gate["scientific_control_firewall"]["registry_controls"])
        installed = set(
            gate["scientific_control_firewall"]["installed_controls"])
        if any(name in environment for name in forbidden - installed):
            raise ValueError(
                "discovery worker source/control firewall did not close")
        return environment

    def _record_discovery_artifact(self, campaign_id, role, path):
        """Update machine-local operational routing, never repository canon."""
        path = self._regular_local_file(path, "discovery action output")
        registry_path = os.path.join(self.work, "campaigns.json")
        registry = self._registry()
        campaigns = registry.get("campaigns")
        if not isinstance(campaigns, dict):
            raise ValueError("operational campaign registry is malformed")
        entry = campaigns.get(campaign_id)
        if not isinstance(entry, dict) or entry.get("kind") != "discovery":
            raise ValueError("discovery campaign disappeared before output accounting")
        artifacts = entry.setdefault("artifacts", {})
        if not isinstance(artifacts, dict):
            raise ValueError("discovery artifact accounting is malformed")
        artifacts[role] = path
        os.makedirs(self.work, exist_ok=True)
        temporary = registry_path + ".tmp.%d" % os.getpid()
        with open(temporary, "w") as handle:
            json.dump(registry, handle, indent=1, sort_keys=True)
            handle.write("\n")
        os.replace(temporary, registry_path)

    def _discovery_runtime_attestation_binding(self, document, context):
        """Bind, but do not interpret, the adapter validator's observation."""
        import exact_runtime_attestation as EXACT_RUNTIME

        try:
            attestation = document["body"]["runtime_attestation"]
        except (KeyError, TypeError) as exc:
            raise ValueError(
                "validated discovery result lacks runtime attestation"
            ) from exc
        required_keys = context["claim_gate"]["runtime_attestation"][
            "required_keys"]
        try:
            EXACT_RUNTIME.validate_recorded(
                attestation,
                required_keys=required_keys,
                repo=self.root)
        except jsonschema.ValidationError as exc:
            raise ValueError(
                "discovery runtime-attestation schema rejected: %s" %
                exc.message) from exc
        return {
            "schema": attestation["schema"],
            "attestation_id": attestation["attestation_id"],
            "observation_context": attestation["observation_context"],
            "canonical_sha256": EXACT_RUNTIME.canonical_digest(attestation),
        }

    def _check_discovery_result_binding(self, document, context):
        """Independently bind an adapter result to the selected claim gate."""
        if not isinstance(document, dict):
            raise ValueError("discovery adapter result is not an object")
        gate = context["claim_gate"]
        result_contract = context["adapter"].get("result_contract")
        runtime_required = context["adapter"].get(
            "runtime_attestation_contract") == (
                "exact-runtime-attestation@v1")
        if result_contract == "first-positive-result@v1":
            import first_positive as FIRST_POSITIVE
            result_path = context.get("adapter_output_path")
            if not result_path:
                raise ValueError("first-positive adapter output accounting is absent")
            try:
                FIRST_POSITIVE.validate_result(
                    document,
                    context["campaign_file"],
                    root=context["candidate_root"],
                    result_root=os.path.dirname(result_path),
                    repo=self.root)
            except jsonschema.ValidationError as exc:
                raise ValueError(
                    "first-positive result schema rejected: %s" %
                    exc.message) from exc
            observed = {
                "campaign_id": document["body"]["campaign"]["campaign_id"],
                "campaign_sha256": document["body"]["campaign"][
                    "file_sha256"],
                "candidate_record_id": document["body"]["candidate"][
                    "candidate_record_id"],
                "obligation_plan_sha256": document["body"][
                    "obligation_plan"]["sha256"],
            }
            runtime_binding = (
                self._discovery_runtime_attestation_binding(
                    document, context)
                if runtime_required else None)
        elif result_contract == (
                "causal-discovery-positive-result@v1-candidate"):
            import causal_discovery_positive as CAUSAL_POSITIVE
            result_path = context.get("adapter_output_path")
            if not result_path:
                raise ValueError(
                    "causal discovery adapter output accounting is absent")
            try:
                CAUSAL_POSITIVE.validate_immediate_run_output(
                    document, context["campaign_file"],
                    root=context["candidate_root"],
                    result_root=os.path.dirname(result_path),
                    repo=self.root)
            except jsonschema.ValidationError as exc:
                raise ValueError(
                    "causal discovery result schema rejected: %s" %
                    exc.message) from exc
            observed = {
                field: document.get(field)
                for field in (
                    "campaign_id", "campaign_sha256",
                    "candidate_record_id", "obligation_plan_sha256")
            }
            runtime_binding = None
        elif result_contract == (
                "causal-discovery-braided-positive-result@v1-candidate"):
            import causal_discovery_braided_positive as CAUSAL_BRAIDED
            result_path = context.get("adapter_output_path")
            if not result_path:
                raise ValueError(
                    "causal braided discovery output accounting is absent")
            try:
                CAUSAL_BRAIDED.validate_immediate_run_output(
                    document, context["campaign_file"],
                    root=context["candidate_root"],
                    result_root=os.path.dirname(result_path),
                    repo=self.root)
            except jsonschema.ValidationError as exc:
                raise ValueError(
                    "causal braided result schema rejected: %s" %
                    exc.message) from exc
            observed = {
                field: document.get(field)
                for field in (
                    "campaign_id", "campaign_sha256",
                    "candidate_record_id", "obligation_plan_sha256")
            }
            runtime_binding = None
        elif result_contract == (
                "causal-discovery-braided-identity-result@v1-candidate"):
            import causal_discovery_braided_identity as CAUSAL_IDENTITY
            result_path = context.get("adapter_output_path")
            if not result_path:
                raise ValueError(
                    "causal braided identity output accounting is absent")
            try:
                CAUSAL_IDENTITY.validate_immediate_run_output(
                    document, context["campaign_file"],
                    root=context["candidate_root"],
                    result_root=os.path.dirname(result_path),
                    repo=self.root)
            except jsonschema.ValidationError as exc:
                raise ValueError(
                    "causal braided identity schema rejected: %s" %
                    exc.message) from exc
            observed = {
                field: document.get(field)
                for field in (
                    "campaign_id", "campaign_sha256",
                    "candidate_record_id", "obligation_plan_sha256")
            }
            runtime_binding = None
        else:
            observed = {
                field: document.get(field)
                for field in (
                    "campaign_id", "campaign_sha256",
                    "candidate_record_id", "obligation_plan_sha256",
                )
            }
            runtime_binding = None
        if result_contract == "first-positive-replay@v1":
            import first_positive as FIRST_POSITIVE
            try:
                FIRST_POSITIVE.validate_replay(
                    document,
                    context["input_path"],
                    context["campaign_file"],
                    root=context["candidate_root"],
                    repo=self.root)
            except jsonschema.ValidationError as exc:
                raise ValueError(
                    "first-positive replay schema rejected: %s" %
                    exc.message) from exc
            if (
                document["body"]["campaign_id"] !=
                    gate["campaign"]["campaign_id"] or
                document["body"]["candidate_record_id"] !=
                    gate["candidate"]["candidate_record_id"]
            ):
                raise ValueError(
                    "first-positive replay has stale campaign/candidate binding")
            return (
                self._discovery_runtime_attestation_binding(
                    document, context)
                if runtime_required else None)
        if result_contract == (
                "causal-discovery-positive-independent-replay@v1-candidate"):
            import causal_discovery_positive_replay as CAUSAL_REPLAY
            try:
                # The exact frozen adapter has just returned normally.  Check
                # its complete action-local structure here without running
                # the same independent Julia implementation a second time.
                # Persisted consumers must still use validate_replay(), whose
                # contract is a fresh mathematical replay.
                CAUSAL_REPLAY.validate_immediate_builder_output(
                    document, context["input_path"],
                    context["campaign_file"],
                    root=context["candidate_root"], repo=self.root)
            except jsonschema.ValidationError as exc:
                raise ValueError(
                    "causal independent replay schema rejected: %s" %
                    exc.message) from exc
            if (
                    document["body"]["campaign_id"] !=
                        gate["campaign"]["campaign_id"] or
                    document["body"]["candidate_record_id"] !=
                        gate["candidate"]["candidate_record_id"]):
                raise ValueError(
                    "causal independent replay has stale campaign/candidate "
                    "binding")
            return None
        expected = {
            "campaign_id": gate["campaign"]["campaign_id"],
            "campaign_sha256": gate["campaign"]["sha256"],
            "candidate_record_id": gate["candidate"]["candidate_record_id"],
            "obligation_plan_sha256": gate["obligation_plan_sha256"],
        }
        for field, value in expected.items():
            if observed[field] != value:
                raise ValueError(
                    "discovery adapter result has stale %s binding" % field)
        return runtime_binding

    def _discovery_action_output_dir(self, task, adapter_id):
        path = os.path.realpath(os.path.join(
            self.work, "discovery_actions",
            "%s-%s-%d" % (
                self._slug(task["task"]), self._slug(adapter_id),
                time.time_ns())))
        os.makedirs(path, exist_ok=False)
        return path

    def _run_discovery_command(self, argv, budget_s, environment):
        result = subprocess.run(
            argv, cwd=self.root, env=environment,
            capture_output=True, text=True,
            timeout=_timeout_seconds(budget_s))
        if result.returncode != 0:
            raise RunnerError(
                "registered discovery adapter process failed "
                "(exit %d)" % result.returncode)
        return result

    def _exec_discovery_causal_positive(
            self, task, directive, budget_s, context, environment):
        output_dir = self._discovery_action_output_dir(
            task, directive["params"]["adapter"])
        command = [
            sys.executable,
            self._p("prototype", "causal_discovery_positive.py"),
            "run", context["campaign_file"],
            "--root", context["candidate_root"],
            "--output-dir", output_dir,
            "--repo", self.root,
        ]
        self._run_discovery_command(command, budget_s, environment)
        result_path = os.path.join(
            output_dir, "causal_discovery_positive_result.json")
        result_path = self._regular_local_file(
            result_path, "causal discovery positive result")
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import canonical_identity as CI
        document = CI.loads_exact_json(
            open(result_path, "rb").read().decode("utf-8"))
        context["adapter_output_path"] = result_path
        context["adapter_output_artifact"] = (
            "causal_discovery_positive_result", result_path)
        return document, (
            "causal_discovery_positive.validate_immediate_run_output")

    def _exec_discovery_causal_braided_positive(
            self, task, directive, budget_s, context, environment):
        output_dir = self._discovery_action_output_dir(
            task, directive["params"]["adapter"])
        command = [
            sys.executable,
            self._p("prototype", "causal_discovery_braided_positive.py"),
            "run", context["campaign_file"],
            "--root", context["candidate_root"],
            "--output-dir", output_dir,
            "--repo", self.root,
        ]
        self._run_discovery_command(command, budget_s, environment)
        result_path = os.path.join(
            output_dir, "causal_discovery_braided_positive_result.json")
        result_path = self._regular_local_file(
            result_path, "causal braided discovery positive result")
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import canonical_identity as CI
        document = CI.loads_exact_json(
            open(result_path, "rb").read().decode("utf-8"))
        context["adapter_output_path"] = result_path
        context["adapter_output_artifact"] = (
            "causal_discovery_braided_positive_result", result_path)
        return document, (
            "causal_discovery_braided_positive."
            "validate_immediate_run_output")

    def _exec_discovery_causal_braided_identity(
            self, task, directive, budget_s, context, environment):
        output_dir = self._discovery_action_output_dir(
            task, directive["params"]["adapter"])
        command = [
            sys.executable,
            self._p("prototype", "causal_discovery_braided_identity.py"),
            "run", context["campaign_file"],
            "--root", context["candidate_root"],
            "--output-dir", output_dir,
            "--repo", self.root,
        ]
        self._run_discovery_command(command, budget_s, environment)
        result_path = os.path.join(
            output_dir, "causal_discovery_braided_identity_result.json")
        result_path = self._regular_local_file(
            result_path, "causal braided discovery identity result")
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import canonical_identity as CI
        document = CI.loads_exact_json(
            open(result_path, "rb").read().decode("utf-8"))
        context["adapter_output_path"] = result_path
        context["adapter_output_artifact"] = (
            "causal_discovery_braided_identity_result", result_path)
        return document, (
            "causal_discovery_braided_identity."
            "validate_immediate_run_output")

    def _exec_discovery_first_positive(
            self, task, directive, budget_s, context, environment):
        output_dir = self._discovery_action_output_dir(
            task, directive["params"]["adapter"])
        command = [
            sys.executable,
            self._p("prototype", "first_positive.py"),
            "run", context["campaign_file"],
            "--root", context["candidate_root"],
            "--output-dir", output_dir,
            "--repo", self.root,
        ]
        self._run_discovery_command(command, budget_s, environment)
        result_path = os.path.join(output_dir, "first_positive_result.json")
        result_path = self._regular_local_file(
            result_path, "first-positive result")
        validate = [
            sys.executable,
            self._p("prototype", "first_positive.py"),
            "validate", result_path, context["campaign_file"],
            "--root", context["candidate_root"],
            "--repo", self.root,
        ]
        self._run_discovery_command(validate, budget_s, environment)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import theory_candidate as CANDIDATE
        document = CANDIDATE._load_json_bytes(
            open(result_path, "rb").read(),
            "first-positive result", allow_float=False)
        context["adapter_output_path"] = result_path
        context["adapter_output_artifact"] = (
            "first_positive_result", result_path)
        return document, "first_positive.validate_result"

    def _exec_discovery_causal_positive_replay(
            self, task, directive, budget_s, context, environment):
        source_path = context["input_path"]
        output_dir = self._discovery_action_output_dir(
            task, directive["params"]["adapter"])
        replay_path = os.path.join(
            output_dir,
            "causal_discovery_positive_independent_replay.json")
        command = [
            sys.executable,
            self._p("prototype", "causal_discovery_positive_replay.py"),
            "replay", source_path, context["campaign_file"],
            "--root", context["candidate_root"],
            "--output", replay_path,
            "--repo", self.root,
        ]
        self._run_discovery_command(command, budget_s, environment)
        replay_path = self._regular_local_file(
            replay_path, "causal independent replay")
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import canonical_identity as CI
        document = CI.loads_exact_json(
            open(replay_path, "rb").read().decode("utf-8"))
        context["adapter_output_artifact"] = (
            "causal_discovery_positive_independent_replay", replay_path)
        return (
            document,
            "causal_discovery_positive_replay."
            "validate_immediate_builder_output")

    def _exec_discovery_first_positive_replay(
            self, task, directive, budget_s, context, environment):
        result_path = context["input_path"]
        output_dir = self._discovery_action_output_dir(
            task, directive["params"]["adapter"])
        replay_path = os.path.join(output_dir, "first_positive_replay.json")
        command = [
            sys.executable,
            self._p("prototype", "first_positive.py"),
            "replay", result_path, context["campaign_file"],
            "--root", context["candidate_root"],
            "--output", replay_path,
            "--repo", self.root,
        ]
        self._run_discovery_command(command, budget_s, environment)
        replay_path = self._regular_local_file(
            replay_path, "first-positive replay")
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import theory_candidate as CANDIDATE
        document = CANDIDATE._load_json_bytes(
            open(replay_path, "rb").read(),
            "first-positive replay", allow_float=False)
        context["adapter_output_artifact"] = (
            "first_positive_replay", replay_path)
        return document, "first_positive.fresh_exact_replay"

    def _exec_discovery_action(self, task, directive, budget_s):
        context = self._discovery_action_context(directive)
        environment = self._discovery_source_blind_environment(context)
        executor = context["adapter"]["execute"]
        document, adjudicator = executor(
            task, directive, budget_s, context, environment)
        runtime_attestation = self._check_discovery_result_binding(
            document, context)
        gate = context["claim_gate"]
        try:
            fresh_gate = self._discovery_action_context(directive)[
                "claim_gate"]
        except (OSError, ValueError, TypeError) as exc:
            raise ValueError(
                "discovery claim gate became invalid during execution: %s" %
                exc) from exc
        if self._canonical_json(fresh_gate) != self._canonical_json(gate):
            raise ValueError(
                "discovery claim gate changed during execution")
        result_bytes = self._canonical_json(document)
        receipt = {
            "schema": "main-agent-discovery-action-receipt@v1",
            "authority":
                "mechanical_adapter_receipt_no_agent_verdict_no_writer",
            "action_role": gate["action_role"],
            "adapter": gate["adapter"],
            "claim_gate_sha256": gate["claim_gate_sha256"],
            "campaign_id": gate["campaign"]["campaign_id"],
            "campaign_sha256": gate["campaign"]["sha256"],
            "candidate_record_id": gate["candidate"]["candidate_record_id"],
            "obligation_plan_sha256": gate["obligation_plan_sha256"],
            "runtime_attestation": runtime_attestation,
            "item_accounting": {
                "input_item_count": 1,
                "input_items_sha256": gate["item_accounting"]["items_sha256"],
                "adapter_input": gate["item_accounting"]["adapter_input"],
                "adapter_result_schema": document.get("schema"),
                "adapter_result_sha256": _sha256(result_bytes),
            },
            "adapter_result": document,
            "scientific_effect":
                "ONLY_THE_REGISTERED_MECHANICAL_RESULT_NOT_AN_AGENT_VERDICT",
        }
        _no_local_paths(receipt)
        _no_absolute_strings(receipt, "discovery_action_receipt")
        output_artifact = context.get("adapter_output_artifact")
        if output_artifact is not None:
            role, path = output_artifact
            self._record_discovery_artifact(
                directive["params"]["campaign"], role, path)
        return receipt, adjudicator

    # ---------------- current theory verb kinds (deterministic, no LLM backend)

    @staticmethod
    def _repo_rel(path):
        if not isinstance(path, str) or not path or "\\" in path:
            raise ValueError("path must be a non-empty POSIX repository-relative string")
        if path.startswith("/") or posixpath.normpath(path) != path:
            raise ValueError("path is not canonical repository-relative: %r" % path)
        if path in (".", "..") or path.startswith("../"):
            raise ValueError("path escapes the repository: %r" % path)
        return path

    @staticmethod
    def _guarded_writer_path(path):
        return (
            path == "tasks/ledger.jsonl" or
            any(path.startswith(prefix)
                for prefix in _GUARDED_WRITER_PATHS[:-1])
        )

    def _file_sha256(self, rel):
        rel = self._repo_rel(rel)
        path = self._p(*rel.split("/"))
        if os.path.islink(path) or not os.path.isfile(path):
            raise ValueError("attested file is absent, non-regular, or a symlink: %s" %
                             rel)
        with open(path, "rb") as handle:
            return _sha256(handle.read())

    def _git(self, *args, check=True, env=None):
        result = subprocess.run(
            ["git", "-C", self.root] + list(args),
            capture_output=True, text=True, env=env)
        if check and result.returncode != 0:
            raise RunnerError("git %s failed" % " ".join(args[:2]))
        return result

    def _differs_from_head(self, rel):
        rel = self._repo_rel(rel)
        old = subprocess.run(
            ["git", "-C", self.root, "show", "HEAD:" + rel],
            capture_output=True)
        if old.returncode != 0:
            return True
        with open(self._p(*rel.split("/")), "rb") as handle:
            return old.stdout != handle.read()

    @staticmethod
    def _slug(value):
        return re.sub(r"[^A-Za-z0-9_-]", "-", str(value))[:60]

    def _artifact_rel(self, task, kind, doc):
        slug = self._slug(doc.get(kind["slug_key"], "artifact"))
        return os.path.join(
            kind["dest"], "%s__%s.json" % (task["task"], slug))

    def _registry(self):
        path = os.path.join(self.work, "campaigns.json")
        return json.load(open(path)) if os.path.exists(path) else {"campaigns": {}}

    @staticmethod
    def _pid_alive(pid):
        try:
            os.kill(int(pid), 0)
            return True
        except Exception:                                  # noqa: BLE001
            return False

    def _ready_campaign_exited(self, task, directive):
        cid = directive.get("params", {}).get("campaign")
        if not cid:
            return True, ""                  # malformed param surfaces at execute time
        c = self._registry()["campaigns"].get(cid)
        if c is None:
            return True, ""                  # unknown campaign surfaces at execute time
        if self._pid_alive(c["pid"]):
            return False, "WAITING: campaign %s still live (pid %s)" % (cid, c["pid"])
        return True, ""

    def _ready_algorithm_digest(self, task, directive):
        rel = directive.get("params", {}).get("digest_artifact")
        try:
            rel = self._repo_rel(rel)
        except ValueError as exc:
            return False, "BAD_DIRECTIVE: %s" % exc
        if not (
            rel.startswith("proposals/ops/") and
            rel.endswith(".json")
        ):
            return False, "BAD_DIRECTIVE: algorithm digest must be a proposals/ops JSON"
        if not os.path.isfile(self._p(*rel.split("/"))):
            return False, "WAITING: algorithm digest artifact is not available yet"
        return True, ""

    def _ensure_task(self, task_id, title, directive, depends_on):
        if not isinstance(task_id, str) or not _TASK_ID.fullmatch(task_id):
            raise ValueError("next task id must be a portable identifier")
        note = EXEC_PREFIX + json.dumps(
            directive, sort_keys=True, separators=(",", ":"))
        tasks = self._fold_ledger()
        if task_id in tasks:
            old = tasks[task_id]
            old_directive, reason = self._directive(old)
            if (
                old["title"] == title and
                old["depends_on"] == depends_on and
                reason is None and
                old_directive == directive
            ):
                return False
            raise ValueError("next task id %r already exists with different content" %
                             task_id)
        args = ["add", task_id, title, "--note", note]
        if depends_on:
            args += ["--depends", ",".join(depends_on)]
        self._ledger_cli(*args)
        return True

    def _exec_next_wave(self, task, directive, budget_s):
        """Choose and enqueue the next typed campaign action.

        Blind budget escalation is diagnostic only: it occurs solely for an
        unattributed timeout tail and for a finite number of rungs. Named
        walls route to algorithm work, never to indefinite retry. The
        scientific obligation remains open in every branch.
        """
        params = directive.get("params", {})
        cid = params.get("campaign")
        next_id = params.get("next_task")
        if not cid:
            raise ValueError("directive params need 'campaign'")
        if not next_id:
            raise ValueError("directive params need 'next_task'")
        c = self._registry()["campaigns"].get(cid)
        if c is None:
            raise ValueError("unknown campaign %r in the ops registry" % cid)
        rung = params.get("diagnostic_rung", 0)
        max_rungs = params.get("max_diagnostic_rungs", 2)
        multiplier = params.get("budget_multiplier", 2)
        if not (
            isinstance(rung, int) and rung >= 0 and
            isinstance(max_rungs, int) and max_rungs >= 0 and
            isinstance(multiplier, int) and multiplier >= 1
        ):
            raise ValueError("diagnostic rung policy must use nonnegative integer "
                             "rungs and a positive integer multiplier")

        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import wall_digest
        digest = wall_digest.digest(c["run_dir"])
        digest["campaign"] = cid
        current_artifact = self._artifact_rel(
            task, self.kinds["campaign-next-wave"],
            {"campaign": cid})
        walls = set(digest["summary_by_wall"])
        created = []

        if digest["unresolved"] == 0:
            next_directive = {
                "kind": "harvest-validate",
                "params": {"campaign": cid},
            }
            commit_files = params.get("commit_files")
            if commit_files is not None:
                next_directive["params"]["commit_files"] = commit_files
            title = "Validate whole-set closure for %s" % cid
            self._ensure_task(
                next_id, title, next_directive, [task["task"]])
            created.append(next_id)
            action = "harvest_validate"
        elif (
            walls == {"UNATTRIBUTED_NO_FORENSICS"} and
            rung < max_rungs and
            int(c.get("budget", 0)) > 0
        ):
            followup = params.get("followup_task")
            if not followup:
                raise ValueError(
                    "an unattributed diagnostic retry needs 'followup_task'")
            next_budget = int(c["budget"]) * multiplier
            retry_params = {
                "campaign": cid,
                "budget": next_budget,
            }
            if "jobs" in c:
                retry_params["jobs"] = int(c["jobs"])
            if "mem_envelope_gb" in c:
                retry_params["mem_envelope_gb"] = float(
                    c["mem_envelope_gb"])
            retry_directive = {
                "kind": "campaign-retry-wave",
                "params": retry_params,
            }
            self._ensure_task(
                next_id,
                "Diagnostic retry wave %d for %s" % (rung + 1, cid),
                retry_directive,
                [task["task"]])
            followup_params = {
                "campaign": cid,
                "next_task": params.get(
                    "post_retry_task",
                    followup + "-NEXT"),
                "followup_task": params.get(
                    "post_retry_followup_task",
                    followup + "-FOLLOWUP"),
                "diagnostic_rung": rung + 1,
                "max_diagnostic_rungs": max_rungs,
                "budget_multiplier": multiplier,
            }
            if params.get("commit_files") is not None:
                followup_params["commit_files"] = params["commit_files"]
            self._ensure_task(
                followup,
                "Choose the next action after diagnostic wave %d for %s" %
                (rung + 1, cid),
                {"kind": "campaign-next-wave",
                 "params": followup_params},
                [next_id])
            created += [next_id, followup]
            action = "diagnostic_retry"
        else:
            proposal_directive = {
                "kind": "algorithm-proposal",
                "params": {
                    "digest_artifact":
                        current_artifact.replace(os.sep, "/"),
                    "wall_ids": sorted(walls),
                },
            }
            self._ensure_task(
                next_id,
                "Propose a falsifiable exact route for %s" % cid,
                proposal_directive,
                [task["task"]])
            created.append(next_id)
            action = "algorithm_proposal"

        return {
            "kind": "campaign-next-wave",
            "campaign": cid,
            "diagnostic_rung": rung,
            "maximum_diagnostic_rungs": max_rungs,
            "unresolved": digest["unresolved"],
            "summary_by_wall": digest["summary_by_wall"],
            "forensics_gap": digest["forensics_gap"]["present"],
            "wall_digest": digest,
            "action": action,
            "created_tasks": created,
            "scientific_obligation_retired": False,
        }, (
            "current run-summary state + mechanical wall digest + "
            "bounded diagnostic escalation policy")

    def _ops(self, *argv, timeout=None):
        r = subprocess.run([sys.executable, self._p("prototype", "ops.py")]
                           + list(argv), capture_output=True, text=True,
                           timeout=timeout, cwd=self.root)
        return r

    def _exec_retry_wave(self, task, directive, budget_s):
        params = directive.get("params", {})
        cid = params.get("campaign")
        if not cid:
            raise ValueError("directive params need 'campaign'")
        wave_budget = str(params.get("budget", 7200))
        args = ["campaign", "resume", cid, "--budget", wave_budget]
        if "jobs" in params:
            args += ["--jobs", str(params["jobs"])]
        if "mem_envelope_gb" in params:
            args += [
                "--mem-envelope-gb",
                str(params["mem_envelope_gb"])]
        r = self._ops(*args, timeout=_timeout_seconds(budget_s))
        out = (r.stdout or "") + (r.stderr or "")
        if r.returncode != 0:
            raise RunnerError("campaign resume failed: %s" % out.strip()[-400:])
        c = self._registry()["campaigns"].get(cid, {})
        if not self._pid_alive(c.get("pid", -1)):          # postcondition: wave is LIVE
            raise ValueError("resume reported success but campaign %s is not live "
                             "(registry pid %s)" % (cid, c.get("pid")))
        # NO raw verb output in the artifact: shell output carries machine-local paths;
        # committed artifacts stay machine-portable (run ids + repo-relative refs only).
        doc = {"kind": "campaign-retry-wave", "campaign": cid,
               "budget_s": int(wave_budget), "pid_live": True}
        if "mem_envelope_gb" in params:
            doc["mem_envelope_gb"] = float(params["mem_envelope_gb"])
        return doc, "ops.py campaign resume + registry pid-live postcondition"

    def _exec_knife_trial(self, task, directive, budget_s):
        """Run the named exact route-invariance twin gate.

        The protocol name maps to a committed command list. Directives cannot
        inject shell or choose a weaker checker. A timeout is operational and
        admits nothing; any test mismatch rejects the proposed method.
        """
        params = directive.get("params", {})
        protocol = params.get("protocol")
        if protocol != "exact-route-invariance@v1":
            raise ValueError(
                "knife-trial protocol must be 'exact-route-invariance@v1'")
        julia = os.environ.get("JULIA_BIN", "").strip()
        project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
        python = os.environ.get("AUTOTQFT_PYTHON", sys.executable).strip()
        julia = shutil.which(julia) if julia else None
        if not julia:
            raise RunnerError("knife trial needs the configured Julia executable")
        expected_project = self._p("prototype", "jl")
        if os.path.realpath(project) != os.path.realpath(expected_project):
            raise RunnerError("knife trial needs this checkout's pinned Julia project")
        base = [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
        ]
        image = os.environ.get("JULIA_SYSIMAGE", "").strip()
        if image:
            base += ["-J", image]
        tests = [
            ("positive-strata campaign contracts", [
                python, self._p("prototype", "positive_strata_test.py")]),
            ("exact intake gate", base + [
                self._p("prototype", "jl", "gate_test.jl")]),
            ("C4 route and witness controls", base + [
                self._p("prototype", "jl", "c4_test.jl")]),
            ("positive and hexagon route invariance", base + [
                self._p("prototype", "jl",
                        "positive_completeness_test.jl")]),
        ]
        env = dict(os.environ)
        for name in (
            "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
            "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS",
        ):
            env[name] = "1"
        deadline = None if budget_s == 0 else time.monotonic() + budget_s
        rows = []
        for name, command in tests:
            timeout = None if deadline is None else max(
                0.001, deadline - time.monotonic())
            started = time.monotonic()
            result = subprocess.run(
                command, cwd=self.root, env=env,
                capture_output=True, text=True, timeout=timeout)
            seconds = round(time.monotonic() - started, 3)
            if result.returncode != 0:
                raise ValueError(
                    "knife twin gate failed at %s; method is not admissible" %
                    name)
            rows.append({
                "test": name,
                "status": "PASS",
                "seconds": seconds,
            })
        return {
            "kind": "knife-trial",
            "protocol": protocol,
            "tests": rows,
            "known_good_reproduction": True,
            "certificate_replay_controls": True,
            "fail_closed_negative_controls": True,
            "scientific_verdict": False,
            "admissible_effect":
                "engineering route may proceed; theorem scope is unchanged",
        }, (
            "committed exact-route twin gate: known-good reproduction + "
            "certificate replay + fail-closed controls")

    @staticmethod
    def _events_contiguous(path):
        """(distinct-seq count, ok) for kb/events.jsonl's REAL invariant: integer seqs,
        monotone non-decreasing line to line, and the DISTINCT seq values form the
        gapless range 1..max.  Consecutive lines legitimately SHARE a seq — the
        intent+commit pair of the plan-then-commit ingest pattern (kb-ingest playbook);
        line-number == seq is the task_ledger convention, NOT this file's."""
        seen, prev, line_no = set(), 0, 0
        for line in open(path):
            line = line.strip()
            if not line:
                continue
            line_no += 1
            ev = json.loads(line)
            s = ev.get("seq")
            if not isinstance(s, int) or s < 1 or s < prev:
                return line_no, False
            prev = s
            seen.add(s)
        ok = (not seen) or (seen == set(range(1, max(seen) + 1)))
        return len(seen), ok

    def _exec_harvest_validate(self, task, directive, budget_s):
        params = directive.get("params", {})
        cid = params.get("campaign", "")
        allow_partial = params.get("allow_partial_checkpoint", False)
        if not isinstance(allow_partial, bool):
            raise ValueError("allow_partial_checkpoint must be Boolean")
        out_json = os.path.join(self.work, "harvest_audit_%s.json" % task["task"])
        r = subprocess.run([sys.executable,
                            self._p("prototype", "coverage_audit.py"),
                            "--json", out_json],
                           capture_output=True, text=True,
                           timeout=_timeout_seconds(budget_s),
                           cwd=self.root)
        if r.returncode != 0 and not os.path.exists(out_json):
            raise RunnerError("coverage_audit did not run: %s"
                              % ((r.stderr or r.stdout).strip()[-400:]))
        audit = json.load(open(out_json))
        events_path = self._p("kb", "events.jsonl")
        n_events, contiguous = self._events_contiguous(events_path)
        quarantine = {}
        c = self._registry()["campaigns"].get(cid)
        if c is None:
            raise ValueError("unknown campaign %r in the ops registry" % cid)
        if (
            not allow_partial and
            not (
                isinstance(c.get("snapshot"), str) and
                _GIT_OID.fullmatch(c["snapshot"])
            )
        ):
            raise ValueError(
                "whole-set validation requires a frozen campaign snapshot")
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import wall_digest
        for row in wall_digest.current_residual_rows(c["run_dir"]):
            key = row.get("reason", "?")
            quarantine[key] = quarantine.get(key, 0) + 1
        accounting_green = bool(
            audit.get("accounting_green", audit.get("green")))
        audited_scope_complete = bool(
            audit.get("audited_scope_complete", False))
        residual_count = sum(quarantine.values())
        doc = {"kind": "harvest-validate", "campaign": cid,
               "campaign_kind": c.get("kind"),
               "campaign_snapshot": c.get("snapshot"),
               "campaign_run": os.path.basename(
                   os.path.normpath(c["run_dir"])),
               "validation_scope": (
                   "partial_checkpoint" if allow_partial else
                   "whole_set_closure"),
               "coverage_accounting_green": accounting_green,
               "coverage_audited_scope_complete":
                   audited_scope_complete,
               "coverage_leaks": audit.get("leaks_total"),
               "coverage_deferred": audit.get("deferred_total"),
               "whole_set_closure_eligible": (
                   audited_scope_complete and residual_count == 0),
               "events": {"count": n_events, "contiguous": contiguous},
               "quarantine_remaining": quarantine,
               "operational_residual_count": residual_count}
        commit_files = params.get("commit_files")
        if commit_files is not None:
            if allow_partial:
                raise ValueError(
                    "a partial checkpoint cannot attest a commit set")
            if not (
                isinstance(commit_files, list) and commit_files and
                all(isinstance(path, str) for path in commit_files)
            ):
                raise ValueError(
                    "commit_files must be a non-empty list of paths")
            if len(set(commit_files)) != len(commit_files):
                raise ValueError("commit_files contains duplicates")
            bound = {}
            for path in sorted(commit_files):
                path = self._repo_rel(path)
                if not self._guarded_writer_path(path):
                    raise ValueError(
                        "harvest validation may attest only guarded writer "
                        "output, got %s" % path)
                bound[path] = self._file_sha256(path)
            doc["commit_files_sha256"] = bound
        if not accounting_green:
            raise ValueError("coverage accounting RED (%s leaks) -- validation blocked, the "
                             "red list is the todo inventory" % audit.get("leaks_total"))
        if not contiguous:
            raise ValueError("kb/events.jsonl seq NOT contiguous at %d -- event-log "
                             "integrity broken, do not commit" % n_events)
        if not allow_partial:
            if residual_count:
                raise ValueError(
                    "whole-set closure has %d operational residual(s); "
                    "retry with raised or disabled watchdogs" % residual_count)
            if not audited_scope_complete:
                raise ValueError(
                    "whole-set closure has named deferred obligations; "
                    "NO-LEAK accounting green does not complete the audited scope")
        adjudicator = (
            "partial checkpoint only: NO-LEAK accounting + event-log integrity; "
            "not scientific closure"
            if allow_partial else
            "audited_scope_complete + zero operational residuals + "
            "event-log integrity; applies only to the declared campaign scope")
        return doc, adjudicator

    def _exec_wall_digest(self, task, directive, budget_s):
        """Mechanical triage of a campaign's unresolved tail (algorithm-evolution lane,
        first station): every quarantined ring attributed to a named wall or honestly
        UNATTRIBUTED; the artifact is the knife line's demand queue."""
        params = directive.get("params", {})
        cid = params.get("campaign")
        if not cid:
            raise ValueError("directive params need 'campaign'")
        c = self._registry()["campaigns"].get(cid)
        if c is None:
            raise ValueError("unknown campaign %r in the ops registry" % cid)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import wall_digest
        doc = wall_digest.digest(c["run_dir"])
        doc["campaign"] = cid
        return doc, "wall_digest.digest (named-wall registry + death signatures; " \
                    "unattributed stays unattributed)"

    def _accepted_validation(self, rel, expected_sha):
        rel = self._repo_rel(rel)
        if not (
            rel.startswith("proposals/ops/") and
            rel.endswith(".run.json")
        ):
            raise ValueError(
                "validation_manifest must be a proposals/ops run manifest")
        manifest_bytes = open(
            self._p(*rel.split("/")), "rb").read()
        if (
            not isinstance(expected_sha, str) or
            not _HEX_SHA256.fullmatch(expected_sha) or
            _sha256(manifest_bytes) != expected_sha
        ):
            raise ValueError("validation manifest digest mismatch")
        manifest = json.loads(manifest_bytes)
        if not (
            manifest.get("schema") == "agent-run@v1" and
            manifest.get("kind") == "harvest-validate" and
            manifest.get("verdict") == "ACCEPTED" and
            manifest.get("backend") == "verb"
        ):
            raise ValueError(
                "validation manifest is not an ACCEPTED harvest-validate run")
        artifact_rel = self._repo_rel(manifest.get("artifact"))
        artifact_bytes = open(
            self._p(*artifact_rel.split("/")), "rb").read()
        if _sha256(artifact_bytes) != manifest.get("artifact_sha256"):
            raise ValueError("validation artifact digest mismatch")
        doc = json.loads(artifact_bytes)
        if not (
            doc.get("kind") == "harvest-validate" and
            doc.get("validation_scope") == "whole_set_closure" and
            doc.get("coverage_accounting_green") is True and
            doc.get("coverage_audited_scope_complete") is True and
            doc.get("whole_set_closure_eligible") is True and
            doc.get("operational_residual_count") == 0 and
            doc.get("events", {}).get("contiguous") is True and
            isinstance(doc.get("campaign_snapshot"), str) and
            _GIT_OID.fullmatch(doc["campaign_snapshot"])
        ):
            raise ValueError(
                "validation artifact is not eligible for whole-set commit")
        files = doc.get("commit_files_sha256")
        if not isinstance(files, dict) or not files:
            raise ValueError(
                "validation artifact does not bind guarded writer output")
        for path, digest in files.items():
            path = self._repo_rel(path)
            if not self._guarded_writer_path(path):
                raise ValueError(
                    "validation artifact binds a non-writer path: %s" % path)
            if (
                not isinstance(digest, str) or
                not _HEX_SHA256.fullmatch(digest) or
                self._file_sha256(path) != digest
            ):
                raise ValueError(
                    "validated writer output changed after acceptance: %s" %
                    path)
        return manifest, doc, artifact_rel

    def _exec_harvest_commit(self, task, directive, budget_s):
        params = directive.get("params", {})
        source_rel = params.get("validation_manifest")
        source_sha = params.get("validation_manifest_sha256")
        source_manifest, source_doc, source_artifact = (
            self._accepted_validation(source_rel, source_sha))
        campaign = source_doc.get("campaign")
        if not isinstance(campaign, str) or not _TASK_ID.fullmatch(campaign):
            raise ValueError(
                "validated campaign id is not portable enough for a commit")
        message = "Record validated harvest for %s" % campaign
        supplied_message = params.get("message")
        if supplied_message is not None and supplied_message != message:
            raise ValueError(
                "harvest commit message is mechanically derived from campaign id")
        expected_campaign = params.get("campaign")
        if expected_campaign and expected_campaign != campaign:
            raise ValueError(
                "harvest commit campaign does not match validation artifact")
        changed = [
            path for path in source_doc["commit_files_sha256"]
            if self._differs_from_head(path)
        ]
        if not changed:
            raise ValueError(
                "validated commit set contains no writer delta relative to HEAD")
        return {
            "kind": "harvest-commit",
            "campaign": campaign,
            "source_validation_manifest": source_rel,
            "source_validation_manifest_sha256": source_sha,
            "source_validation_artifact": source_artifact,
            "source_validation_artifact_sha256":
                source_manifest["artifact_sha256"],
            "writer_files": sorted(source_doc["commit_files_sha256"]),
            "writer_files_changed": sorted(changed),
            "message": message,
            "push_performed": False,
        }, (
            "accepted whole-set validation + exact writer-file hashes; "
            "local commit only, no push")

    def _post_harvest_commit(
            self, task, directive, rel, mrel, doc, manifest):
        """Bind, stage, machine-verify, and locally commit one accepted harvest."""
        hooks = self._git("config", "core.hooksPath", check=False)
        if hooks.returncode != 0 or hooks.stdout.strip() != "scripts/githooks":
            raise RunnerError(
                "machine harvest commit requires the repository-native hooks")
        staged = self._git(
            "diff", "--cached", "--quiet", check=False)
        if staged.returncode not in (0, 1):
            raise RunnerError("could not inspect the git index")
        if staged.returncode == 1:
            raise RunnerError(
                "machine harvest commit requires an initially empty index")
        upstream = self._git(
            "rev-parse", "--abbrev-ref", "--symbolic-full-name",
            "@{upstream}", check=False)
        if upstream.returncode != 0:
            raise RunnerError("machine harvest commit requires a configured upstream")
        ahead = self._git(
            "rev-list", "--count", "@{upstream}..HEAD")
        if int(ahead.stdout.strip()) >= 20:
            raise RunnerError(
                "unpushed-commit ceiling reached; loop must park before committing")

        source_manifest, source_doc, source_artifact = (
            self._accepted_validation(
                doc["source_validation_manifest"],
                doc["source_validation_manifest_sha256"]))
        desired = set(source_doc["commit_files_sha256"])
        desired.update({
            doc["source_validation_manifest"],
            source_artifact,
            rel.replace(os.sep, "/"),
            "tasks/ledger.jsonl",
        })
        changed = sorted(
            path for path in desired
            if self._differs_from_head(path))
        source_changed = set(source_doc["commit_files_sha256"]) & set(changed)
        if not source_changed:
            raise RunnerError(
                "writer output no longer differs from HEAD at commit time")

        # This capability ends at a local machine-attested commit.  Its exact
        # accepted whole-set manifest and staged-set guard own this boundary.
        # The development-push gate belongs to the later push and must run on
        # that exact commit, not on this still-mutable pre-commit worktree.
        for path, digest in source_doc["commit_files_sha256"].items():
            if self._file_sha256(path) != digest:
                raise RunnerError(
                    "writer output changed before the attested commit")

        commit_files = {
            path: self._file_sha256(path)
            for path in changed
        }
        manifest["commit_files_sha256"] = commit_files
        with open(self._p(*mrel.split("/")), "w") as handle:
            json.dump(manifest, handle, indent=1, sort_keys=True)
            handle.write("\n")
        stage_paths = changed + [mrel.replace(os.sep, "/")]
        staged_by_us = False
        try:
            self._git("add", "--", *stage_paths)
            staged_by_us = True
            token = self._file_sha256(mrel.replace(os.sep, "/"))
            env = dict(os.environ)
            env.pop("AUTOTQFT_DATA_COMMIT", None)
            env["AUTOTQFT_MACHINE_COMMIT"] = token
            check = subprocess.run(
                [sys.executable,
                 self._p("scripts", "hooks", "machine_commit_check.py")],
                cwd=self.root, env=env, capture_output=True, text=True)
            if check.returncode != 0:
                raise RunnerError("machine-attestation preflight failed")
            commit = self._git(
                "commit", "-q", "-m", doc["message"],
                env=env, check=False)
            if commit.returncode != 0:
                raise RunnerError("git commit rejected the machine attestation")
            head = self._git("rev-parse", "HEAD").stdout.strip()
            return head
        except Exception:
            if staged_by_us:
                self._git(
                    "restore", "--staged", "--", *stage_paths,
                    check=False)
            raise

    # -------------------------------------------------- state advance (committed writers)

    def _ledger_cli(self, *args):
        r = subprocess.run([sys.executable, self._p("scripts", "task_ledger.py")]
                           + list(args), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("ledger CLI failed: %s" % (r.stderr or r.stdout).strip())
        return r.stdout

    # -------------------------------------------------- the step

    def step(self, backend="claude-cli", task_id=None, budget_s=None):
        """ONE closed loop: schedule -> lease -> session -> adjudicate -> advance."""
        picks, skips = self.eligible()
        if task_id is not None:
            picks = [(t, d) for t, d in picks if t["task"] == task_id]
            if not picks:
                raise SystemExit("task %r is not eligible (missing, closed, leased, "
                                 "no/bad directive, or unmet deps)" % task_id)
        if not picks:
            return {"verdict": "NOOP", "skips": skips}
        task, directive = picks[0]
        kind = self.kinds[directive["kind"]]
        budget = kind["budget_s"] if budget_s is None else budget_s
        _timeout_seconds(budget)
        is_verb = kind.get("executor") == "verb"
        allowed_backends = kind.get("allowed_backends")
        if (
                not is_verb and allowed_backends is not None and
                backend not in allowed_backends):
            raise ValueError(
                "kind %s does not permit backend %s" %
                (directive["kind"], backend))

        run_id = "%s-%d" % (task["task"], int(time.time()))
        run_dir = os.path.join(self.work, "agent_runs", run_id)
        os.makedirs(run_dir, exist_ok=True)
        system_prompt, task_prompt, text, model = "", "", None, None
        if not is_verb:
            system_prompt = open(self._p("harness", "generated",
                                         kind["profile"] + ".system.md")).read()
            task_prompt = kind["prompt"](task, directive, kind)
            open(os.path.join(run_dir, "system.md"), "w").write(system_prompt)
            open(os.path.join(run_dir, "task.md"), "w").write(task_prompt)
        open(os.path.join(run_dir, "directive.json"), "w").write(
            json.dumps(directive, indent=1, sort_keys=True))
        self._ledger_cli("set", task["task"], "in_progress", "--note",
                         "agent-lease %s started=%d" % (run_id, int(time.time())))

        t0 = time.time()
        verdict, detail, doc, adjudicator = None, "", None, None
        sandbox_record = None
        generation_record = None
        if is_verb:
            try:
                doc, adjudicator = kind["execute"](task, directive, budget)
                _no_local_paths(doc)
                verdict = "ACCEPTED"
            except subprocess.TimeoutExpired:
                verdict, detail = "TIMEOUT_BUDGET", "verb exceeded %ds" % budget
            except RunnerError as e:
                verdict, detail = "RUNNER_ERROR", str(e)
            except ValueError as e:
                verdict, detail = "REJECTED_CONTRACT", str(e)
            except OSError as e:
                verdict, detail = "RUNNER_ERROR", (
                    "verb could not access a required local resource "
                    "(%s)" % type(e).__name__)
            model = "verb"
            text = json.dumps(doc, sort_keys=True) if doc is not None else detail
            open(os.path.join(run_dir, "output.txt"), "w").write(text or "")
        else:
            call_kwargs = {"tools": kind["tools"], "cwd": self.root}
            if kind.get("generation") is not None:
                call_kwargs["max_output_tokens"] = (
                    kind["generation"]["max_output_tokens"])
            if kind.get("sandbox") is not None:
                # The profile is already validated at construction time; hand the backend the
                # per-run mount/identity context so it can materialize the docker invocation.
                call_kwargs["sandbox"] = {
                    "profile": kind["sandbox"],
                    "repo_root": self.root,
                    "run_dir": run_dir,
                    "work_root": self.work,
                    "kind_name": directive["kind"],
                }
            try:
                res = BACKENDS[backend](system_prompt, task_prompt, budget, **call_kwargs)
                text, model = res["text"], res["model"]
                sandbox_record = res.get("sandbox_record")
                generation_record = _generation_record(
                    kind.get("generation"), budget, kind["tools"],
                    res.get("usage"))
            except subprocess.TimeoutExpired:
                verdict, detail = "TIMEOUT_BUDGET", "backend exceeded %ds" % budget
            except sandbox_rt.SandboxUnavailable as e:
                verdict, detail = "RUNNER_ERROR", str(e)
            except RunnerError as e:
                verdict, detail = "RUNNER_ERROR", str(e)
            if text is not None:
                open(os.path.join(run_dir, "output.txt"), "w").write(text)
                try:
                    doc, adjudicator = kind["adjudicate"](
                        text, kind, directive)
                    _no_local_paths(doc)
                    verdict = "ACCEPTED"
                except ParseError as e:
                    verdict, detail = "PARSE_ERROR", str(e)
                except ValueError as e:
                    verdict, detail = "REJECTED_CONTRACT", str(e)
        seconds = round(time.time() - t0, 2)

        backend_name = "verb" if is_verb else backend
        result = {"verdict": verdict, "task": task["task"], "kind": directive["kind"],
                  "run": run_id, "backend": backend_name, "seconds": seconds,
                  "detail": detail, "skips": skips}
        if verdict == "ACCEPTED":
            rel = self._artifact_rel(task, kind, doc)
            artifact = json.dumps(doc, indent=1, sort_keys=True) + "\n"
            os.makedirs(self._p(kind["dest"]), exist_ok=True)
            open(self._p(rel), "w").write(artifact)
            manifest = {"schema": "agent-run@v1", "run": run_id, "task": task["task"],
                        "kind": directive["kind"], "profile": kind["profile"],
                        "backend": backend_name, "model": model, "started": int(t0),
                        "seconds": seconds, "verdict": verdict,
                        "adjudicator": adjudicator, "artifact": rel.replace(os.sep, "/"),
                        "prompt_sha256": _sha256(system_prompt + "\n" + task_prompt),
                        "output_sha256": _sha256(text),
                        "artifact_sha256": _sha256(artifact)}
            if sandbox_record is not None:
                manifest["sandbox"] = sandbox_record
            if generation_record is not None:
                manifest["generation"] = generation_record
            mrel = rel[:-len(".json")] + ".run.json"
            open(self._p(mrel), "w").write(
                json.dumps(manifest, indent=1, sort_keys=True) + "\n")
            self._ledger_cli("set", task["task"], "done", "--evidence",
                             "agent-run %s: ACCEPTED %s sha256=%s; adjudicator=%s; "
                             "backend=%s" % (run_id, rel.replace(os.sep, "/"),
                                             manifest["artifact_sha256"][:16],
                                             adjudicator, backend_name))
            result.update(artifact=rel.replace(os.sep, "/"),
                          manifest=mrel.replace(os.sep, "/"))
            if kind.get("commit_after_accept"):
                try:
                    commit_sha = self._post_harvest_commit(
                        task, directive, rel, mrel, doc, manifest)
                    result["commit"] = commit_sha
                except (RunnerError, ValueError, OSError) as exc:
                    detail = str(exc)
                    verdict = "RUNNER_ERROR"
                    result.update(verdict=verdict, detail=detail)
                    fail_note = (
                        "agent-run %s: RUNNER_ERROR -- %s" %
                        (run_id, detail[:300]))
                    failed = self._failed_attempts(task) + 1
                    if failed >= kind["max_attempts"]:
                        self._ledger_cli(
                            "set", task["task"], "blocked", "--note",
                            "HUMAN-GATE: %d/%d attempts exhausted; %s" %
                            (failed, kind["max_attempts"], fail_note))
                        result["escalated"] = "HUMAN-GATE"
                    else:
                        self._ledger_cli(
                            "set", task["task"], "queued", "--note",
                            fail_note)
        else:
            fail_note = "agent-run %s: %s -- %s" % (run_id, verdict, detail[:300])
            failed = self._failed_attempts(task) + 1
            if failed >= kind["max_attempts"]:
                self._ledger_cli("set", task["task"], "blocked", "--note",
                                 "HUMAN-GATE: %d/%d attempts exhausted; %s"
                                 % (failed, kind["max_attempts"], fail_note))
                result["escalated"] = "HUMAN-GATE"
            else:
                self._ledger_cli("set", task["task"], "queued", "--note", fail_note)
        if sandbox_record is not None:
            result["sandbox"] = sandbox_record
        open(os.path.join(run_dir, "run.json"), "w").write(
            json.dumps(result, indent=1, sort_keys=True) + "\n")
        return result

    def strategic_step(
            self, controller_backend="claude-cli",
            worker_backend="claude-cli", controller_budget_s=300):
        """Nominate one eligible action, then execute it through ``step``.

        A controller failure is operational and does not touch a scientific
        task's lease or attempt count.  The state is re-derived after the
        session.  Any stale or invalid nomination is replaced by a mechanical
        FIFO action from a fresh state; both paths use the identical downstream
        executor and adjudicator.
        """
        if controller_backend not in BACKENDS:
            raise ValueError(
                "unknown controller backend %r" % controller_backend)
        if worker_backend not in BACKENDS:
            raise ValueError("unknown worker backend %r" % worker_backend)
        _timeout_seconds(controller_budget_s)

        state = self.main_agent_state()
        if not state["eligible_actions"]:
            return {
                "verdict": "NOOP",
                "controller_verdict": "NOOP",
                "selection_source": None,
                "skips": [
                    (row["task"], row["reason"])
                    for row in state["visible_skips"]
                ],
            }

        run_id = "MAIN-%d" % time.time_ns()
        control_dir = self._p("proposals", "control")
        os.makedirs(control_dir, exist_ok=True)
        local_dir = os.path.join(self.work, "agent_runs", run_id)
        os.makedirs(local_dir, exist_ok=True)
        state_rel = "proposals/control/%s.state.json" % run_id
        state_bytes = self._pretty_json(state)
        with open(self._p(*state_rel.split("/")), "wb") as handle:
            handle.write(state_bytes)
        state_sha = _sha256(state_bytes)

        profile = "main-agent"
        system_prompt = open(self._p(
            "harness", "generated",
            profile + ".system.md")).read()
        task_prompt = self._prompt_main_agent(
            state, state_rel, state_sha)
        open(os.path.join(local_dir, "system.md"), "w").write(
            system_prompt)
        open(os.path.join(local_dir, "task.md"), "w").write(
            task_prompt)

        started = time.time()
        text, model, controller_verdict, detail = None, None, None, ""
        action_doc, action = None, None
        try:
            result = BACKENDS[controller_backend](
                system_prompt, task_prompt, controller_budget_s,
                tools=(), cwd=self.root)
            text, model = result["text"], result["model"]
        except subprocess.TimeoutExpired:
            controller_verdict = "TIMEOUT_BUDGET"
            detail = "main-agent controller exceeded its operational budget"
        except RunnerError as exc:
            controller_verdict = "RUNNER_ERROR"
            detail = str(exc)
        if text is not None:
            open(os.path.join(local_dir, "output.txt"), "w").write(text)
            try:
                action_doc, action = self._adjudicate_main_agent_action(
                    text, state, state_rel, state_sha)
                current = self.main_agent_state()
                if self._canonical_json(current) != self._canonical_json(state):
                    controller_verdict = "REJECTED_STALE_STATE"
                    detail = (
                        "eligible state changed while the controller reasoned")
                    action_doc, action = None, None
                else:
                    controller_verdict = "ACCEPTED"
            except ParseError as exc:
                controller_verdict = "PARSE_ERROR"
                detail = str(exc)
            except (OSError, ValueError, TypeError) as exc:
                controller_verdict = "REJECTED_CONTRACT"
                detail = str(exc)

        if action_doc is None:
            fresh = self.main_agent_state()
            if self._canonical_json(fresh) != self._canonical_json(state):
                state = fresh
                state_rel = (
                    "proposals/control/%s.fallback.state.json" % run_id)
                state_bytes = self._pretty_json(state)
                with open(self._p(*state_rel.split("/")), "wb") as handle:
                    handle.write(state_bytes)
                state_sha = _sha256(state_bytes)
            action_doc, action = self._fallback_action(
                state, state_rel, state_sha, controller_verdict)
            if action_doc is None:
                return {
                    "verdict": "NOOP",
                    "controller_verdict": controller_verdict,
                    "selection_source": None,
                    "detail": detail,
                    "skips": [
                        (row["task"], row["reason"])
                        for row in state["visible_skips"]
                    ],
                }
            sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
            from main_agent_contracts import validate_main_agent_action
            validate_main_agent_action(action_doc)

        _no_local_paths(action_doc)
        action_rel = "proposals/control/%s.action.json" % run_id
        action_bytes = self._pretty_json(action_doc)
        with open(self._p(*action_rel.split("/")), "wb") as handle:
            handle.write(action_bytes)
        action_sha = _sha256(action_bytes)

        manifest_rel = "proposals/control/%s.run.json" % run_id
        manifest = {
            "schema": "main-agent-run@v1",
            "run": run_id,
            "profile": profile,
            "backend": controller_backend,
            "model": model,
            "started": int(started),
            "seconds": round(time.time() - started, 2),
            "controller_verdict": controller_verdict,
            "selection_source": action_doc["selection_source"],
            "state": state_rel,
            "state_sha256": state_sha,
            "action": action_rel,
            "action_sha256": action_sha,
            "prompt_sha256": _sha256(
                system_prompt + "\n" + task_prompt),
            "output_sha256": (
                _sha256(text) if text is not None else None),
            "selected_task": action["task"],
            "action_fingerprint": action["action_fingerprint"],
            "claim_gate_sha256": action["claim_gate"].get(
                "claim_gate_sha256"),
            "execution": None,
        }
        _no_local_paths(manifest)
        with open(self._p(*manifest_rel.split("/")), "wb") as handle:
            handle.write(self._pretty_json(manifest))

        self._ledger_cli(
            "note", action["task"],
            "main-agent-decision %s: source=%s state=%s action=%s%s" %
            (
                run_id, action_doc["selection_source"],
                state_sha[:16], action_sha[:16],
                (
                    " claim-gate=%s" % action["claim_gate"][
                        "claim_gate_sha256"][:16]
                    if action["claim_gate"].get("claim_gate_sha256") else
                    ""
                ),
            ))
        try:
            execution = self.step(
                backend=worker_backend, task_id=action["task"])
        except SystemExit:
            execution = {
                "verdict": "RUNNER_ERROR",
                "task": action["task"],
                "kind": action["kind"],
                "detail":
                    "nominated task lost eligibility before lease; no "
                    "scientific verdict was issued",
                "control_race": True,
            }
        manifest["execution"] = {
            "verdict": execution["verdict"],
            "task": execution.get("task"),
            "kind": execution.get("kind"),
            "run": execution.get("run"),
            "artifact": execution.get("artifact"),
            "manifest": execution.get("manifest"),
        }
        with open(self._p(*manifest_rel.split("/")), "wb") as handle:
            handle.write(self._pretty_json(manifest))
        open(os.path.join(local_dir, "run.json"), "w").write(
            json.dumps({
                "controller_verdict": controller_verdict,
                "selection_source": action_doc["selection_source"],
                "state": state_rel,
                "action": action_rel,
                "manifest": manifest_rel,
                "execution": execution,
                "detail": detail,
            }, indent=1, sort_keys=True) + "\n")
        return {
            "verdict": execution["verdict"],
            "controller_verdict": controller_verdict,
            "selection_source": action_doc["selection_source"],
            "task": action["task"],
            "kind": action["kind"],
            "state": state_rel,
            "action": action_rel,
            "manifest": manifest_rel,
            "execution": execution,
            "detail": (
                "" if controller_verdict == "ACCEPTED" else
                "controller failed closed; deterministic FIFO fallback ran"),
            "skips": [
                (row["task"], row["reason"])
                for row in state["visible_skips"]
            ],
        }

    # -------------------------------------------------- the loop (increment 2)

    def loop(self, backend="claude-cli", max_steps=20):
        """Steps until NOOP, the step ceiling, or a consecutively-failing backend."""
        out = []
        reclaimed = self.reclaim()
        if reclaimed:
            out.append({"verdict": "RECLAIMED", "tasks": reclaimed})
        consec_runner_err = 0
        for _ in range(max_steps):
            r = self.step(backend=backend)
            out.append(r)
            if r["verdict"] == "NOOP":
                break
            consec_runner_err = (consec_runner_err + 1
                                 if r["verdict"] == "RUNNER_ERROR" else 0)
            if consec_runner_err >= 2:
                out.append({"verdict": "ABORT",
                            "detail": "backend failed twice consecutively; stopping "
                                      "the loop instead of burning attempts"})
                break
        return out

    def strategic_loop(
            self, controller_backend="claude-cli",
            worker_backend="claude-cli", controller_budget_s=300,
            max_steps=20):
        """Run strategic nominations until NOOP or a worker backend failure."""
        out = []
        reclaimed = self.reclaim()
        if reclaimed:
            out.append({"verdict": "RECLAIMED", "tasks": reclaimed})
        consecutive_worker_errors = 0
        for _ in range(max_steps):
            result = self.strategic_step(
                controller_backend=controller_backend,
                worker_backend=worker_backend,
                controller_budget_s=controller_budget_s)
            out.append(result)
            if result["verdict"] == "NOOP":
                break
            consecutive_worker_errors = (
                consecutive_worker_errors + 1
                if result["verdict"] == "RUNNER_ERROR" else 0)
            if consecutive_worker_errors >= 2:
                out.append({
                    "verdict": "ABORT",
                    "detail":
                        "worker execution failed twice consecutively; "
                        "controller fallback cannot turn failure into progress",
                })
                break
        return out

    @staticmethod
    def waiting(results):
        """Task ids currently in a WAITING skip, from a loop()/step() result list."""
        last = results[-1] if results else {}
        return [tid for tid, reason in last.get("skips", [])
                if reason.startswith("WAITING")]
