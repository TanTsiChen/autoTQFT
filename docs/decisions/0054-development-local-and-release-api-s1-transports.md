# 0054 — Development-local and release-API S1 transports

**Status:** accepted human development and release-boundary decision,
2026-09-04; development-local execution authorized; release API credentials,
transport qualification, product allocation, admission, and release deferred

**Builds on:** [ADR 0051](0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)

## Context

S1 must run during scientific development without making independent API-key
management a prerequisite. The local machine already has separately
authenticated Codex commands. Their authentication must remain private to the
Codex runtime and must never enter repository source, logs, evidence, or Git.

## Decision

S1 has two execution contracts over one frozen prompt, response schema, and
downstream scientific path.

1. `development-local` invokes local Codex in an ephemeral fresh empty
   workspace with user/repository rules excluded, a read-only sandbox, and the
   exact output schema. The event stream must contain one generation lifecycle,
   reasoning, and one final message; any tool event rejects the whole run.
2. A machine-local ignored command list may order Codex command aliases.
   Missing commands and explicit credit/quota failures may advance to the next
   alias. Authentication, schema, tool-use, output, and other operational
   failures do not.
3. The project neither reads nor copies any Codex auth file. The retained
   manifest records only the selected command alias, Codex version, model,
   prompt/output hashes, elapsed time, and authority-false generation envelope.
   It records the CLI runtime tool set as not enumerated and requires zero
   observed use. Because the CLI exposes no output-token limit option, that
   configured limit is `null`; only the release API contract records `4096`.
4. `release-api` retains the single tool-free OpenAI-compatible request. It
   uses a separate release credential only when product/release work begins.
5. Both contracts feed the identical deterministic complete `N/F/R`, canonical
   verifier, SP2 identity, and retained-evidence path. Development-local S1 can
   select the development proposal mix, but it does not qualify or substitute
   for the later release transport.

This is one proposer owner with two transports, not a scheduler, account
manager, generic provider framework, completion path, or verifier path.

## Nonclaims

This decision does not establish model advantage, a permanent LLM share,
category validity, novelty, release readiness, credential availability, or
product authority.
