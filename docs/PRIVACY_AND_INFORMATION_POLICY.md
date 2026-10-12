# Privacy and information policy

**Audience:** repository, data, runtime and publication-boundary contributors
**Status:** active for the repository profile; later-surface policy is draft
**Purpose:** separate repository leak lint from future information controls

The project must preserve scientific provenance without publishing credentials,
personal workstation details, private infrastructure or restricted scientific
content. Different surfaces require different controls; the current repository
lint is only the first of them.

## Information classes

- **Secret:** credentials, private keys, session material and authentication
  tokens. These never belong in repository or scientific artifacts.
- **Private operational information:** local account/profile aliases and their
  selection or fallback order, authentication locations, personal paths and
  addresses, private endpoints, internal hosts, machine-specific deployment
  settings, and raw environment or command dumps.
- **Restricted scientific information:** embargoed data, licensed inputs or
  collaborator material whose distribution is not authorized.
- **Public:** information reviewed and admitted for its intended publication
  surface.

Classification depends on both content and destination. A value safe in a
private runtime is not automatically safe in Git, logs, an export or a public
database view.

## Local configuration boundary

This rule applies to every development session and repository component.
Concrete local configuration stays in the local environment or ignored local
configuration files. It must not enter source defaults, agent instructions,
documentation, reports, task records, committed templates, or configuration
published to a remote repository or service. Local account aliases are private
operational information even when they contain no credential.

Versioned configuration and documentation describe supported keys, how values
are supplied, portable project defaults, and synthetic examples or explicit
placeholders. Runtime code reads the configured values through those interfaces;
it must not embed a developer's account list, fallback order, directory layout,
private service address, or host resource allocation. Review templates and
generated configuration as carefully as handwritten source.

Use neutral experiment/run identifiers in output paths and evidence references.
Keep any mapping to local accounts or infrastructure in local configuration.
Retain scientifically relevant provenance such as source/dependency versions,
effective model and method, precision, simulation parameters, thread counts,
and measured cost without identifying the local authentication configuration.

Before a commit, handoff, issue/PR comment, upload, or remote configuration
update, inspect both content and names, including generated reports, linked
artifacts and attachments. An ignored or external work directory is local
storage, not permission to publish its contents. Raw operational archives remain
local unless reviewed and sanitized for the intended recipient; preserve
original scientific evidence and identify sanitized exports as derivatives.
The existing scanner supports this review but does not recognize every possible
local alias or configuration value.

Cluster execution uses a common private `clusters` configuration mapping, not
site-specific source defaults. A workspace copy belongs at
`.autotqft/clusters.local.json`, or callers may share an external private file.
Only the reserved-example profile and the format are versioned. CI rejects
forced local cluster profiles, RFC1918 address literals, configured SSH
destinations and identifying PBS fields; it does not need the real configuration
or credentials. Raw scheduler output, submission scripts and operational job
records also remain private. The [PBS interface](../prototype/autotqft/execution/PBS.md)
describes the actual boundary.

## Repository profile

The current profile implements a small deterministic lint for common accidental
disclosures in repository text. It checks credential-shaped assignments and
known token forms, private-key markers, authorization material, user-specific
paths and email, private API or network endpoints, operational dumps and
sensitive filenames.

The matcher accepts explicit placeholders, runtime environment references and
reserved example domains or addresses. Its rules and positive/negative corpus
are versioned together.

The script enumerates non-ignored working-tree files, index blobs, reachable
Git-history blobs and COMMIT MESSAGES (commit objects were a scan blind spot
until 2026-07-23). Rules include a conversation-bleed tripwire: committed
content and messages are English by convention, and CJK text in a complete
NUL-free valid-UTF-8 blob is a finding (a verbatim design-conversation quote is
an operator-identity signal). Opaque binary numerical data is not reclassified
as prose merely because a byte run decodes; byte-oriented credential, path and
endpoint rules still inspect it. The routine pre-push/pull-request mode is
INCREMENTAL against a verified frontier and binds only the current `HEAD`
lineage (a clean verdict for an immutable blob under a pinned ruleset is
permanent; ruleset change / missing frontier / missing recorded tip forces a
cold current-lineage rescan). The explicit `all` mode remains the all-ref full
audit, re-run weekly and on manual dispatch in CI. Named,
content-addressed historical debt (exempt commits/blobs accepted by the lead's
ruling) lives inside the scanner source, visible in review — see the governance
policy for the rewrite-vs-named-debt rule. The scanner does not parse
programming languages, inspect archives recursively, decrypt content or prove
the absence of every possible disclosure. Those limitations are part of its
claim, not hidden failures.

The project applies this profile directly through the local script and the same
CI workflow; there is no generic repository validator or admission framework.
Diagnostics contain only the phase, rule, logical file ordinal and line; they
must not echo the matched value or a physical workspace path.

## Other project surfaces

Future capabilities need controls owned by their actual boundary:

- runtime configuration and egress policy for external services;
- artifact admission for prompts, tool traces, numerical outputs and archives;
- write-time classification for the scientific knowledge base;
- export and public-release review for generated datasets and dossiers; and
- retention, deletion and tombstone policy for governed scientific records.

These controls may reuse simple matchers, but they are not responsibilities of
the repository scanner. Their contracts will be designed and tested with the
capability that creates the surface.

## Development and diagnostics

Tests use only synthetic values, explicit placeholders and reserved example
names. Real secrets, private endpoints and personal paths are never copied into
a fixture to prove that a rule works.

Programs should avoid collecting raw environment, prompts, command lines or
provider responses unless the scientific or operational purpose requires them.
When retention is necessary, the receiving artifact declares its information
class and admission result. Redaction is a presentation rule, not evidence that
the underlying retained artifact is safe.

## Findings and exceptions

A finding or scanner error blocks the corresponding repository operation.
Ordinary false positives are resolved by improving a narrowly specified rule or
using a documented synthetic placeholder, with regression tests. A waiver must
not admit a real credential.

Restricted scientific data may eventually require a versioned, scoped human
authorization at its actual storage or export boundary. Such authorization does
not weaken the repository's secret rules or silently reclassify historical
artifacts.

## History remediation

Once prohibited information enters Git history, deleting it at the tip leaves
the original object reachable. Remediation therefore begins at the earliest
affected commit and rewrites every descendant that depends on it. The complete
replacement history is rescanned before publication.

If a credential was exposed, rotate it regardless of whether history was
rewritten. Remote caches, forks, logs and provider-retained copies require
separate incident assessment; a clean local scan is not proof of erasure.

History rewrite is exceptional and must not be hidden inside an ordinary repair
commit. Project policy requires it when an actual repository leak is found
(credentials, personal identity, machine paths); the scanner then checks the
replacement history. For soft identity signals judged by the lead not to
warrant a rewrite, the governed alternative is the scanner's named,
content-addressed debt list (see REPOSITORY_GOVERNANCE.md, "Privacy and
history") — never silent suppression. The repository does not build a
universal rewrite transaction platform.

## Evolution

Privacy rules change with a focused positive and negative fixture. New surfaces
are assigned to the component that owns their data and publication boundary.
The policy should grow from observed project needs rather than turning the
repository lint into a general security system.
