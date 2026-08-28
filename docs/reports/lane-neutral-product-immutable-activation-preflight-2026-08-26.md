# Lane-neutral product immutable-activation preflight

**Status:** human review preparation; no trust record, release root, current
scope, product authority, or immutable activation is created here

**Accepted successor:** [ADR 0050](../decisions/0050-lane-neutral-product-comparison-scope-and-trust-selection.md)
accepts the signed-tag architecture while correcting its self-reference: an
activation manifest stored in the activation commit cannot contain that same
commit or tree identity.  The signed annotated tag binds the commit, and the
commit binds the manifest.  The proposal below remains historical preflight
input and is not implementation authority where it differs from ADR 0050.

**Implementation evidence successor (2026-08-27):** the authority-free
comparison projector and an exact-`785b4611` two-clean trial now close the
mechanics of predeclared scope resolution, authenticated product reopen,
P0/P1/P2 equality, independently validated P3 histories, and one retained
generation-one transaction receipt per P3. P3 equality is not a policy
requirement. This does not select a signer or trust anchor and does not create
an activation packet. Construction/relation-edge accounting, evidence
adequacy, fresh selected-final-tip qualification, canonical trust-manifest
implementation, and the human activation decision remain open. See the
[current-view readiness successor](lane-neutral-six-member-current-view-readiness-2026-08-26.md).

## Outcome

The repository has no existing release tag, detached-signature convention, or
out-of-package trust-manifest implementation.  ADR 0043 requires a separately
accepted trust record because a package and a verifier shipped inside that
package cannot authenticate their own bytes.

ADR 0050 accepts the following repository-native architecture:

1. a strict canonical trust manifest outside the portable package;
2. one human-reviewed activation commit containing that manifest and the
   additive activation diff; and
3. a signed annotated Git tag over that exact commit, with the trusted signer
   key or fingerprint distributed independently of the package.

This accepts the architecture, not a concrete signature backend, signer,
independently distributed trust anchor, or activation packet.  Those choices
remain a later human genesis decision.  An out-of-band published digest of the
same commit and manifest remains a possible manual fallback, but supplies less
automatic provenance checking.

## Threat boundary

The trust record should answer only:

- which exact portable package bytes were selected;
- which exact independent release-verifier bytes were selected;
- which exact scientific comparison policy and roots were reviewed;
- which exact activation diff and repository tree were accepted; and
- which human signing identity authorized that selection.

It must not claim that a signature proves package closure, mathematical
correctness, independent replay, scope completeness, or trusted execution.
Those propositions remain the responsibility of the distinct package
verifier and the frozen scientific evidence.

The first trust decision must also state the trusted-computing-base premises
that are outside the portable package, such as signature verification,
operating-system and processor semantics at the selected reproducibility
scope, and the custody of the signing key.  Unstated host facilities must not
silently become scientific dependencies.

## Proposed canonical trust manifest

The manifest should be a strict, additional-properties-forbidden canonical
document with at least:

- schema and trust-policy version;
- immutable human decision identifier and review date;
- activation commit and tree identities;
- portable package schema, content identity, byte count, and SHA-256;
- distinct release-verifier schema, content identity, byte count, and
  SHA-256;
- accepted product-comparison policy identity plus P0/P1/P2/P3 root
  references;
- exact current-scope proposition reference;
- independently reconstructed four-closure receipt references;
- fresh release-replay result and closure references;
- complete affected-review checklist identity;
- explicit trusted-computing-base premises;
- signature format and signer-key fingerprint; and
- every release, writer, current-view, product, novelty, census,
  external-union, and genesis authority false until the separate activation
  transaction succeeds.

The signature envelope should not be included in the bytes whose digest it
signs.  It authenticates the canonical manifest and activation commit by
reference, avoiding a self-referential identity.

## Why a signed Git tag is the recommended default

- It reuses the repository's existing content-addressed commit/tree model
  rather than creating another artifact transport or ledger.
- The tag binds the complete reviewed activation diff, while the manifest
  directly binds package and verifier bytes that may live outside Git.
- Verification can be performed before importing or executing the package.
- A second signer or transparency service can be added later without changing
  the scientific package identity.
- Failure to verify is a typed release-selection failure, not a mathematical
  verdict and not permission to fall back to unsigned current bytes.

The repository currently has no tags and no configured project convention for
GPG, SSH, Minisign, or Sigstore.  The human decision must therefore select the
signature format and independently trusted key before implementation.  The
project should not silently generate or select a signing identity on the
operator's behalf.

## Rejected shortcuts

- **Self-hash in the package:** detects accidental corruption only; an attacker
  or mistaken build can replace both bytes and claimed digest.
- **Verifier bundled only inside the package:** cannot authenticate its own
  implementation or prove which human-reviewed release was selected.
- **Unsigned branch name or moving `main`:** is mutable and does not identify
  one reviewed tree.
- **Task ledger entry alone:** is useful project history but lives in the same
  repository authority domain and is not an independent trust anchor.
- **Signature without exact package closure:** authenticates incomplete or
  incorrectly scoped bytes just as faithfully as correct bytes.
- **Whole-output byte equality as clean-genesis equality:** incorrectly mixes
  transaction lineage with the still-open product-comparison policy.

## Activation packet inventory

The human activation packet should contain, without recomputing category
algebra during the review:

1. the accepted ADR-0050 comparison policy, exact current-scope proposition,
   and P0/P1/P2/P3 roots;
2. the frozen six-member release qualification and portable package roots;
3. the independent package-verifier root and complete public reopen result;
4. exact authority-acceptance, execution-influence, source-byte, and
   artifact/typed-occurrence closure receipts plus independent set-equality
   evidence;
5. the fresh release replay and complete lossless F/R presentation,
   membership, parent, origin, and assurance accounting;
6. the common projector, router, writer, recovery, idempotence, current-view,
   and durable-reopen evidence;
7. the strict trust manifest and independently verifiable signature;
8. privacy, scientific-reference, source-firewall, collision, migration, and
   affected-regression results; and
9. an additive activation diff that changes no predecessor candidate or
   evidence bytes in place.

## Current blockers

The current six-member evidence is not ready for activation because:

- the authority-free semantic scope and P0/P1/P2/P3 mechanics have not been
  freshly qualified at a selected final tip or frozen as an authority-bearing
  activation input, and construction/relation-edge accounting remains
  incomplete;
- the signature format and trusted signer/key are not selected;
- no canonical trust manifest or distinct verification command has been
  implemented;
- the final independently reconstructed package/verifier closure and fresh
  authority-bearing replay remain to be frozen; and
- the additive activation diff does not yet exist.

These blockers do not invalidate the authority-free current-view traversal
and do not block search or retention of another exactly verified positive
category.

## Ordered next actions before activation

1. Freeze the exact ADR-0050 scope and P0/P1/P2/P3 evidence only after its
   remaining edge obligations close.
2. Select the signature format and independently trusted signer/key boundary.
3. Implement the strict trust-manifest schema, canonical builder, and a small
   verifier that receives the trust anchor independently of the package.
4. Freeze the portable package and distinct release verifier, reconstruct all
   four closures independently, and perform the complete fresh replay.
5. Prepare the additive activation diff and assemble this packet with exact
   references.
6. Human-review the packet and sign only the final activation commit.
7. In a fresh process, verify the tag and manifest before opening the package;
   then execute the separately reviewed activation transaction and durable
   reopen.

## Non-claims

This preflight does not choose a key, create a signature, authenticate any
current artifact, approve the proposed comparison policy, or grant immutable
rule, release, admission, current-view, writer, product, novelty, census,
external-union, or genesis authority.
