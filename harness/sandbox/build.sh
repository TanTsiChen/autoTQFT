#!/bin/sh
# Build the machine-local sandbox image. NPM_REGISTRY may be overridden for
# machines behind restricted networks (machine-local concern, never committed).
set -eu
cd "$(dirname "$0")"
docker build \
  ${NPM_REGISTRY:+--build-arg NPM_REGISTRY="$NPM_REGISTRY"} \
  -t autotqft-agent .
docker image inspect autotqft-agent --format 'built autotqft-agent digest={{.Id}}'
