# Scientific reference policy

**Audience:** contributors, scientific reviewers, and agents changing theory or
numerical science
**Status:** active policy; structural bindings are mechanically checked, while
scientific adequacy remains a review obligation
**Purpose:** make every externally sourced scientific dependency traceable to
the result that is actually used

## 1. Rule

When a scientific conclusion in autoTQFT depends on an external theorem,
classification, formula, convention, algorithmic correctness result, or data
interpretation, cite a concrete source at the point of use. A surname, theorem
nickname, paper title without a locator, or remembered attribution is not a
sufficient dependency record.

The citation must let a reviewer answer five questions without reconstructing
private context:

1. Which immutable or versioned source was consulted?
2. Which theorem, proposition, equation, section, page, or table is being used?
3. What proposition does that passage support in this repository?
4. Which hypotheses and conventions must hold here?
5. What is still proved or checked independently rather than inherited from
   the citation?

Scientific correctness dominates citation convenience. If the cited result
does not support the implemented proposition under the checked hypotheses, the
affected scientific claim stays nonterminal until the dependency is corrected
or replaced by a local proof. Adding a citation never repairs an unsound
argument.

## 2. What requires a scientific reference

A binding is required for:

- a theorem or classification used to admit, reject, count, identify, or
  deduplicate a category or topological datum;
- a closed formula or convention used to construct `N`, `F`, `R`, modular,
  pivotal, spherical, ribbon, unitary, or realization data;
- a theorem that turns a finite computation into an exhaustive or terminal
  result, including quotient, trace-form, torsion, field, or enumeration
  arguments;
- a theorem or invariant obstruction used as an ADR 0045 exact-negative proof
  route, including the hypotheses that make the obstruction complete for the
  named subject;
- a paper-derived algorithm whose correctness supplies scientific authority,
  rather than merely implementation speed; and
- a scientific interpretation of an external field or dataset that is not
  explicit in the captured source itself.

No external citation is required for an identity proved directly by the
committed checker from its complete exact inputs, a project-local definition,
or an elementary implementation fact. A local proof must be identified as
local; it must not be described with an uncited theorem name that suggests a
stronger imported result.

Historical narrative and exploratory notes should also cite nontrivial paper
claims, but claim-bearing code, contracts, certificates, and release reports
are backfilled first.

## 3. Source selection

Prefer the primary paper, author manuscript, official book edition, or official
data documentation. Use a secondary exposition when it is the clearest source
for a convention or implementable formula, but label that role and retain a
primary theorem source when scientific authority depends on one.

- Pin an arXiv version whenever the locator or argument can change between
  versions.
- For a published work, record the DOI or official repository URL and edition.
- For a mutable web source, record the source version or capture date and use a
  versioned snapshot when the claim requires replay.
- Do not cite a search-result page, model recollection, generated summary, or
  an uninspected citation chain as scientific authority.
- A later correction or revision triggers a dependency review; it does not
  silently rewrite the meaning of already released evidence.

## 4. Placement and binding

The human-readable index is
[Scientific references](SCIENTIFIC_REFERENCES.md). Each entry has a stable
reference id, full source identity, pin, precise locator, repository role, and
applicability or convention notes.

At each code implementation or theorem-application site, place a nearby comment
of the form `scientific-ref:<reference-id>`. The marker binds the code to the
indexed result; nearby prose records any site-specific translation. A document
normally links the primary source directly near its claim and may additionally
carry the same marker when it describes an implementation dependency.

Self-contained generated scientific artifacts continue to embed the complete
source/version/locator/role record required for their replay. Their stable id
must agree with the index, but the index is not a substitute for artifact-local
evidence.

External-database provenance is different from scientific bibliography.
Snapshot bytes, source-local record identity, field absence, and acquisition
history remain owned by `sources/` and the source-universe artifacts. A paper
citation cannot authenticate a database record, and a database pin cannot
serve as a theorem reference. In particular, a source Boolean `false` records
source polarity only. If a terminal mathematical negative depends on a cited
obstruction theorem, the certificate must bind that theorem, its hypotheses,
the exact subject, and the local checks that discharge those hypotheses.

## 5. Review and enforcement

`python3 scripts/scientific_reference_check.py` checks the decidable structural
contract:

- every declared marker resolves to exactly one indexed reference;
- every indexed entry has the required bibliographic and scientific fields;
- reference ids are unique and the index contains no unused speculative
  entries; and
- tracked scientific text is valid UTF-8 and can be inspected.

The shared pre-push gate runs this check. It deliberately does **not** infer
whether prose or code contains a scientific dependency, whether a source is
primary, or whether its theorem hypotheses match the implementation. Those are
semantic review questions and remain the responsibility of the contributor and
scientific reviewer.

Every review of a scientific change asks:

1. Did the change introduce or alter an external scientific dependency?
2. Is the source itself inspected and correctly attributed?
3. Does the locator support the exact proposition and convention used here?
4. Are all hypotheses represented by exact checks, declared assumptions, or an
   explicit nonterminal limitation?
5. Does independent verification still establish everything the claim says?

If any answer is unknown, record the gap and keep the affected release claim
open. Do not downgrade the question to a documentation typo when it can change
a verdict or completeness statement.

## 6. Literature knowledge and three-database discovery are separate

This policy indexes dependencies actually used to support autoTQFT claims. It
does not define an exhaustive paper universe. Under ADR 0047, open literature
is an early, continuing agent knowledge plane for constructions, theorem
hypotheses, ansatzes, search strategy, and interpretation; it is not a
candidate-bound completeness gate for `THREE_DATABASE_UNMATCHED`.

A literature-derived idea may nominate an untrusted proposal without becoming
evidence. If a theorem, formula, convention, classification, or interpretation
is then used to support a scientific claim, its inspected source and exact
hypothesis/convention bridge must be registered under this policy. Optional
post-discovery literature characterization remains curated provenance and does
not alter the exact three-database comparison verdict.

## 7. Legacy backfill

The policy applies immediately to new or changed scientific code. Existing
claim-bearing paths are being backfilled by risk: terminal theorem applications
first, then formula/convention producers, then historical and expository prose.
The current inventory and unresolved sites are recorded in the
[2026-07-28 scientific-reference audit](reports/scientific-reference-audit-2026-07-28.md).
Until that audit closes, a green structural check means only that declared
bindings are internally complete; it is not a claim that every legacy
dependency has already been found.
