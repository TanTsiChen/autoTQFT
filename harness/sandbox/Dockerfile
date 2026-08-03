# harness/sandbox/Dockerfile — the committed contract for the session sandbox image.
# The BUILT image is machine-local (Julia-sysimage pattern); per-run manifests
# record its digest. Both coding-agent CLIs are pinned exactly.
FROM node:22-bookworm-slim

ARG NPM_REGISTRY=https://registry.npmjs.org/
ARG CLAUDE_CODE_VERSION=2.1.220
ARG CODEX_VERSION=0.146.0

RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-sympy ca-certificates \
    && rm -rf /var/lib/apt/lists/*
# python3-sympy lets a session run the repo's exact checkers as its own
# scratch tool inside the sandbox; adjudication always reruns them outside.

RUN npm install -g --registry "$NPM_REGISTRY" \
      "@anthropic-ai/claude-code@${CLAUDE_CODE_VERSION}" \
      "@openai/codex@${CODEX_VERSION}" \
    && npm cache clean --force

# Non-root: the CLIs refuse permission-bypass modes as root, and the sandbox
# should not hand out root anyway.
RUN useradd -m -u 1001 -d /agenthome -s /bin/bash agent
USER agent
ENV HOME=/agenthome
WORKDIR /repo
