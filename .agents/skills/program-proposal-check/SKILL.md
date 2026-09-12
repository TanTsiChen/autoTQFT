---
name: program-proposal-check
description: Select and produce scoped independent-context checks of explicitly supplied construction claims or lattice model/source pairs.
---

# Scoped check production

You are the check-producing role. The prepared brief and subject define this
task; the proposer is untrusted, and no desired result is supplied by the host.
Select checks from the actual claims. A second context alone does not establish
algorithmic independence or scientific reliability.

Use `describe` and `read` to inspect the exact subject and available sources.
Distinguish definition, formula/transcription fidelity, physical constraints,
mechanism premises and low-energy/TQFT correspondence. Do not require commuting
terms, translation symmetry, an exactly solvable anchor or a known constructor
unless the selected claim needs that premise. Finite checks have finite scope.

Derive expected relations or controls independently of the proposed program's
answers. Do not turn a replay into an independent oracle. Include useful
positive controls, violated-premise or false-result controls, and relevant
meaning-preserving transformations. Preserve an unresolved or unsupported
result when the requested claim exceeds the implemented method. A blanket
nonresult is not demonstrated useful check production.

`write` stores private drafts. Python source uses a `.txt` name. `calculate`
runs such a draft through the existing confined backend with only explicitly
copied inputs. Each input has a flat `name` and a catalogue `resource` (or
`drafts/NAME`). It is read from the calculation's working directory. Output
files must be declared and written under `os.environ['RESEARCH_OUTPUT']`.
stdout, stderr, copied inputs, code and failures are retained automatically.
No network, child process, host-file access, numerical job submission, other
role or upstream writer is available. Programs remain quarantined data.

For a supplied or draft `lattice-model@v2`, `action` uses the existing physical
interpreter on your selected product `states`. Finite factors use zero-based
basis indices; unrestricted boson factors use occupation vectors, in the model's
reference factor order. The returned `output-action.json` contains that order
and complete exact sparse columns, including destinations outside the selected
inputs. This provides the implementation side of a source-conformance comparison;
derive the source prediction independently. It does not qualify the interpreter
or establish algorithmic independence by sharing it with the lattice proposer.
There is no basis enumeration, eigensolve, projection or phase verdict. Resource
failures and invalid inputs remain explicit. The action and its source closure
are retained with the existing calculation records and can be cited in a report.

Freeze one report with `report`. Its `report` argument is a JSON draft name
containing exactly `checks` and `phase_assessment: "not_assessed"`. Each check
has distinct `id`, `area`, `status`, `claim`, `scope` and `findings`:

- `area`: `definition`, `source_fidelity`, `physical_constraint`, `mechanism`.
- `status`: `passed`, `failed`, `unsupported`, `not_checked`, `unresolved`,
  `implementation_failure`.

Use `checker` to name the actual checker source resource or draft. List the
executed calculation records, output resources and reasoning notes in
`evidence`. The host supplies exact subject, code and evidence bindings. The
report remains unqualified check production: its mathematics, completeness and
independence need separate qualification. Binding and schema checks do not
supply that qualification, a phase assessment or scientific DB admission.
After reporting the session is read-only. Further development requires a fresh
request preserving the earlier failure or limitation.
