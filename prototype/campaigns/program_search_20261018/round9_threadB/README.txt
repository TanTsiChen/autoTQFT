Round 9, thread B research artifacts

CARDS.md is the authoritative per-card ledger. TODO.md records stage completion.
No FLAGSHIP.tex will be created unless one card qualifies. No positive novelty
claim follows from an empty or blocked search result.

Run Python and checks from this directory with:
  source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
  python scripts/literature_search.py

The exact mathematical checks (network independent after source retrieval):
  python scripts/exact_tests.py
  python scripts/group_gauntlet.py
  python scripts/products_and_walls.py
  python scripts/exotic_controls.py
  python scripts/verify_artifacts.py

Each script has assertions and writes its certificates to results/. The group
script enumerates all abelian isomorphism types through order 60 and selected
nonabelian groups; it is explicitly not a SmallGroups exhaustion. Products and
fiber products have separate all-power formulas rather than fabricated large
group tables. No test constructs a new VOA or a thermodynamic critical point.

The qualification outcome is no flagship. B905 remains the best numerical
candidate, with exact minima through ten binary generators and the c=16
orbifold-action question at eleven generators unresolved by this audit.
B902 and B911 have new exact failed-card certificates. CARDS.md records the
sources, theorem dependencies, and physical qualifications. No claim of
priority or exhaustive literature coverage is made.

Discovery logs and downloaded sources are under results/literature/.
requests.jsonl records timestamps, URLs, response status, hashes, and extracts.
HTML saved from Scholar or a search engine can be an access-denial page; inspect
the status and text before counting it as evidence. Full-text PDF searches are
recorded separately as the audit progresses.

inputs/ is supplied evidence and is never modified. All mathematical claims
distinguish categorical constructions, formal modular data, and fusion rings.
