# A419 decision audit

Inputs under `inputs/` are read-only. New code and outputs belong to this directory. The mathematical report is `A419_DECISION.tex`; the short response is `final_message.txt`. `TODO.md` tracks completion. A finite search is evidence only, and source reports are distinguished from independently reproduced computations.

Run all Python computations with:

```bash
<conda init script> && conda activate <local-python-env>
python scripts/audit.py
```

`scripts/audit.py` independently reconstructs the input group laws and uses Burnside commuting-triple counts for the gauntlet; it also reconstructs the rank-seven ring by inverting an exact character-evaluation matrix. `scripts/groups.py` searches exact permutation groups, both binary M22 modules, and formula families. Run it with `python scripts/groups.py`. Long computations write incremental JSON results; logs can be redirected into `results/`.

After activating `<local-python-env>`, reproduce the computation with these commands, in order:

```bash
python scripts/audit.py
python scripts/supplement_audit.py
python scripts/s6_double.py
python scripts/groups.py
python scripts/lie_groups.py
python scripts/additional_groups.py
python scripts/quantum.py
python scripts/exotica.py
python scripts/catalogue.py
python scripts/render_report.py
python scripts/validate.py
```

The report's editable sections are in `sections/`; its main template is `scripts/report_template.tex`. The renderer produces the standalone `A419_DECISION.tex`. Exact results include `groups.csv`, `group_catalogue.json`, the two M22 module orbit/stabilizer decompositions, rational WZW certificates, and the Extended Haagerup root-isolation certificate. `category_records.json` contains attained records through rank 10, not a classification above rank 4. The sporadic reference checklist is explicitly unverified except for computed M11, M12 and M22; missing automorphism/cover counts and Landau extrema remain gaps.

The supplementary ring audit prefers retained copies of the 115 raw tensors under `results/sources/rings/`. Their original read-only source was the preceding round's `A/inputs/rings/`, because the decision inputs contained only their audit ledger. Source paths and hashes are recorded.

`scripts/s6_double.py` independently constructs the eleven centralizer character tables of S6, computes the Drinfeld double's S-matrix, and evaluates all 778,688 fusion coefficients exactly. Their maximum is 13, uniquely attained by the cube coefficient of the simple object with five-cycle flux and trivial centralizer character. Its exact tensor and scaled S-matrix are in `results/s6_double_fusion_tensor.npz`; labels, the coefficient histogram, and the arithmetic checks are in `results/s6_double_fusion.json`.

Final artifact validation checks the original input manifest's 28 hashes, exact comparisons and saved certificates, and the standalone TeX structure. The TeX has not been compiled to PDF. Remaining gaps are recorded in `TODO.md` and `results/validation.json`.

The conjecture's exact base is `(5 + sqrt(5))/2`; decimal cutoffs are never used to certify a counterexample. Cached primary sources outside this workspace are read only, with relevant copies and hashes retained under `results/sources/`. External retrieval failures are documented, not interpreted as negative search results.
