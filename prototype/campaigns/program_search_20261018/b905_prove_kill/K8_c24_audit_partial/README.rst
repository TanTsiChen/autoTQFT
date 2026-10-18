K8 independent audit
====================

All generated code and outputs remain in this directory. ``inputs/`` is
read-only evidence. No script from an audited worker is imported or executed.
Mathematical parameters transcribed from reports are documented in the scripts;
the algorithms, finite groups, code operations and root calculations are new.

Environment
-----------

Activate the required environment for every run::

    source ~/miniforge3/etc/profile.d/conda.sh
    conda activate instrMCPdev

The supplied GAP binary needs its own root and a GMP library search path::

    DYLD_LIBRARY_PATH="/opt/homebrew/opt/gmp/lib:$CONDA_PREFIX/lib:../K1/gap/lib" \
      ../K1/gap/bin/gap -l ../K1/gap/share/gap -q -b scripts/mathieu.g

Then run the independent checks::

    python scripts/a1_audit.py
    python scripts/d4_audit.py
    python scripts/orthogonal_models.py
    python scripts/lattice_spotchecks.py
    python scripts/no16_audit.py
    python scripts/no25_audit.py
    python scripts/anomaly_audit.py
    python scripts/a3_dependency.py
    python scripts/d8_dependency.py
    python scripts/d6_support_audit.py

For No. 5, first run GAP with the same options on ``scripts/affine.g``,
then ``python scripts/no5_audit.py``. GAP enumerates subgroup conjugacy
classes of a Sylow group constructed from affine transvections. The Python
script rebuilds every code/module bound and checks the six boundary cases.
``no25_audit.py`` constructs its own matrix models and Fourier partitions,
finds new duals using SciPy, and checks each resulting inequality exactly
as a rational number. It does not consume the supplied optimization output.
The A3 and D8 scripts independently reconstruct the supporting component
bounds. The D6 script reads nine finite problem specifications from the
evidence, rebuilds all their subspace inequalities, solves them again and
checks new rational duals. It does not rerun the larger D6 global optimizer.

``a1_audit.py`` reconstructs Golay from the native Mathieu group, enumerates
actual elementary subgroups, calculates invariant code and cocode spaces,
constructs an independent rank-15 example and checks every type-zero phase
neighbor. ``d4_audit.py`` rebuilds the full semilinear hexacode stabilizer,
all 65 images in its odd-index cover, all 166 central alternatives and a
rank-15 sign-code example. ``orthogonal_models.py`` constructs all nine
local covering representations using exact integer matrices.

``lattice_spotchecks.py`` checks eight diagram stabilizers, the A7/D5 neighbor
by coordinate roots, the D12 saturation code and the A17 torus form.
``no16_audit.py`` enumerates every actual elementary subgroup of the full
outer group, rather than reusing the supplied subgroup representatives.

Primary sources can be downloaded with ``python scripts/fetch_sources.py``.
Their SHA-256 hashes and extracted texts are saved under ``results/sources/``.
The report distinguishes finite recomputation from external classification
theorems and from arguments inspected mathematically.

Continuation without repeating completed computations
-----------------------------------------------------

The completed priority runs are retained. To verify only the continuation::

    source ~/miniforge3/etc/profile.d/conda.sh
    conda activate instrMCPdev
    python scripts/continuation_checks.py

This checks the original input/script hashes and primary PDF hashes, then
checks explicit cohomology cocycles, the metric-group rank transport,
three additional lattice reductions, and the dependency graph. It never
runs the A1, D4, No. 5/16/25, or A7-neighbor producers. The mathematical
proofs establish the arbitrary-rank statements; the finite checks are
corroborating certificates. Existing JSON results are hashed before and
after and remain unchanged.

New certificates are ``results/method_transport_checks.json``,
``results/additional_spotchecks.json``, ``results/dependency_review.json``,
and ``results/continuation_run.json``. The D12 spot check derives all
dimension-24 projective bounds from module dimensions. The A17 torus
check uses its odd-index inclusion instead of the earlier Hermite normal
form. The D8 check revalidates all twelve independent square tables and
the saved neighbor certificates.

The final report distinguishes the 71 known examples from all strongly
regular holomorphic charge-24 VOAs. The latter claim still needs FLM
uniqueness or a separate bound for hypothetical additional zero-weight-one
VOAs. K5's global D6 profile covering/maximization remains an explicit
computational dependency; its nine support LPs were independently checked.

``python scripts/verify_documents.py`` verifies the TeX source structure,
cross-references and bibliography, the short final-message limit, completed
TODO items, and preserved result hashes. Its record is
``results/document_validation.json``. An optional Tectonic rendering attempt
was blocked by sandbox filesystem permissions before TeX evaluation, even
with local cache and resource copies. No successful PDF build or visual
layout verification is claimed; ``results/latex_build.log`` records the error.
