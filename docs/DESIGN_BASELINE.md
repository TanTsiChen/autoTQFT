# Design maturity baseline

**Audience:** contributors reviewing the repository as a whole
**Status:** active design-authority orientation
**Purpose:** distinguish stable direction, exploratory design and released authority

## Purpose

This page explains design maturity and authority. It is not a second project
constitution, a current-task report or a reason to treat every design note as
authoritative. [Project Status](../STATUS.md) owns milestone completion and
active work.

## Stable project direction

The durable direction is summarized by the
[project principles](PROJECT_CONSTITUTION.md),
[scientific overview](SCIENCE_OVERVIEW.md) and
[system overview](SYSTEM_OVERVIEW.md):

- proposals are separated from verification authority;
- exact and numerical claims use different evidence standards;
- proof, refutation and unresolved work are distinct;
- scientific records preserve provenance, versions and history; and
- detailed architecture is learned from real vertical slices.

The accepted decisions that fix this direction in detail are the numbered
[decision records](decisions/) and the [credibility-grading model](CREDIBILITY_GRADING.md):
the candidate-search boundary ([ADR 0002](decisions/0002-candidate-search.md)),
pre-ledger persistence ([ADR 0003](decisions/0003-pre-ledger-persistence.md)), the
TQFT type boundary and object/presentation/realization split
([ADR 0004](decisions/0004-tqft-boundary-and-realizations.md)), the object-spined
realization topology ([ADR 0005](decisions/0005-realization-production-topology.md)),
and the verification engine ([ADR 0006](decisions/0006-verification-engine.md)).
These are `accepted` design baselines, not released capability.

## Foundation authority

The repository foundation is described in the [roadmap](ROADMAP.md) and
[contributing guide](../CONTRIBUTING.md). Its validation and CI results are
engineering evidence, not TQFT evidence.

The detailed Markdown files in this directory are design inputs. They contain
scientific requirements and possible mechanisms that will be tested as their
capabilities are implemented. They do not form one released monolithic
specification, and later practice may replace their schemas, module boundaries
or workflows.

## Future scientific releases

A scientific capability becomes authoritative only through a versioned release
that binds the machine-readable contracts, checker identity, test snapshot and
evidence needed by its claims. Released semantics remain replayable; successor
versions use explicit migration and revalidation rather than silently changing
historical meaning.

The release manifest should eventually be generated from canonical registries.
Until those exist, this page is a human orientation note and must not be cited
as proof that a scientific profile is implemented.
