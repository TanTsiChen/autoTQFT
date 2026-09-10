# Local Codex authentication and lattice authoring pilot

This test qualified reuse of an existing local ChatGPT login by DSH's native
Codex provider and exercised the lattice authoring tools with an actual model.
It did not qualify a topological phase, an effective Hamiltonian, independent
formula conformance or a numerical agent.

## Authentication boundary

The optional [credential source](../../integrations/dsh/packages/bundle/src/codex-home-auth.ts)
reads the selected Codex home's `auth.json` on each request. It passes an access
grant to the existing pi-ai provider, retains the official provider endpoint
and imports no Codex instructions, history or configuration. Refresh/id tokens
are not passed to DSH; renewal and login management remain with Codex. Missing,
malformed and soon-expiring credentials produce redacted errors. The adapter
has no writable credential store or API-key fallback.

Home selection, model/effort and any backup-account order remain local. The
repository supplies the interface and [operating instructions](../INSTALL_AND_OPERATE.md#local-codex-login-for-model-tests),
not account names, auth files or deployment settings. No backup account was
needed for this pilot. File-based and keyring storage are different cases; see
the [official authentication documentation](https://learn.chatgpt.com/docs/auth#credential-storage).

## Controls

- Thirty TypeScript tests passed, including six credential tests and four
  composition tests through the actual pinned DSH CLI. The expired-login
  composition reaches an accounted operational failure before model inference,
  leaves its source fixture unchanged and exports no credential values or
  auth file. Existing category and lattice compositions still pass.
- Nineteen Python worker/lattice-program tests passed. The lifecycle, exact
  development-entry and validation-policy checks passed.
- The privacy scanner's twenty self-tests and the repository scan passed.
  These are scoped controls, not a production access-isolation qualification.

The DSH and pnpm pins remain unchanged. The only added package is the pinned
DSH credential-service interface already used by the installed provider.

## Actual authoring run

The [open task](../design/examples/first-open-lattice-proposal-task.md) supplied
an existing verified Z2 target, its separate physical interpretation, a
three-fermion ambiguity control, the physical grammar/worksheet and a small
set of primary-source abstract pointers. All nine input resources were read
in full. Preparing them left all thirteen retained category files unchanged.
The attempt ran from an external detached source copy; all 7,522 captured
source/build files remained unchanged. Ordinary DSH source accounting is
supplemented by the external exact source inventory.

| Observed item | Result |
| --- | --- |
| Runtime | Pinned DSH `0.1.2-rc.1`, actual model through native Codex authentication |
| Session terminal | `completed`, approximately 702 seconds |
| Recorded tool calls | 27, including the policy canary |
| Frozen model revisions | One, `r0001`, `definition_valid_proposal` |
| Proposer responses | One retained response after correcting an invalid feedback-reference list |
| Category validation requests / numerical studies | Zero / zero |
| Credential checks on retained runtime files | No auth-file copy or exact credential-value match in 36 files, including the exported session |

The model authored a honeycomb spin Hamiltonian with explicit XX, YY and ZZ
bond terms and a small longitudinal field. Its specimen has eight ordinary
two-state factors, dimension 256 and twenty interpreted contributions. The
formula, local matrices, geometry, finite boundary rules and size-extension
prescription were retained separately from the target-aware mechanism notes.
The author treated the bond Hamiltonian as a literature starting point and
claimed no novelty for the perturbation. This identifies the observed proposal;
it does not endorse its proposed phase or effective expansion.

The agent read back its frozen proposal and corrected a refused `respond`
request to cite the permitted frozen feedback record. Its `stop` decision
explicitly ended this bounded authoring attempt while retaining the candidate;
it did not reject the model or claim a scientific negative. The current
response tool records that decision and reason without changing a database or
candidate lifecycle. No numerical feedback was available or invented.

The frozen record keeps `source_fidelity=requires_separate_conformance_or_review`,
`physical_constraints=not_checked` and `phase_assessment=not_assessed`.
The small periodic specimen has short winding cycles; it supplies no bulk
evidence. Full-paper review, independent transcription/physical checks,
effective-model verification and independent numerical evidence remain open.

## Retained bindings

Raw inputs, outputs, session logs, source inventory and a local qualification
record remain outside the checkout. Local account settings and credentials
are not included in this report.

| Artifact | SHA-256 |
| --- | --- |
| Run manifest bytes | `c821b08639259df083e41c929b6a0eb181f8c22597bbce217d8eef4aaf9495d9` |
| Prepared input inventory | `9ef975216d3b726275769833ab1756a6221a6856d09fb2e1199ef8e407a5f8f7` |
| Physical model bytes | `71c0e964415e746cd7d68f139e2d3abd38d6c2724fdd98b33b08cfb5fe86340a` |
| Source formula bytes | `3dabe04c963ab4e0365c5ec2b5aab0e2b55f743e8dfd51c0595437d806aa9a8d` |
| Source/build inventory | `2db9619e3272a53746e52e5bc03ec229778eefae642e00550b654b4b6f3a0807` |

The run record is
`autotqft-dsh-run-sha256:9e8eeac6b3c6373ee58bd0130aa2fe310ff4a0ded248fb423c9c3a9d3505fea0`.
These bindings identify this attempt; they do not supply scientific authority.
