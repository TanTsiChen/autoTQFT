# ED Global Low-Energy Merge Stage

Start with a declared per-sector target and merge converged candidates from all
allowed sectors. If too few candidates exist, extend unsaturated sectors. Once
the requested global count exists, continue every sector that could still
contain a lower state until it is exhausted, has sufficient states under the
declared conservative rule, or supplies sound next-state evidence above the
current threshold.

If the eigensolver cannot provide sound next-state coverage, use a conservative
completion rule or mark coverage `UNRESOLVED`. Sort by energy, quantum-number
labels with explicit null ordering, and sector state index. Emit
`low-energy-spectrum-v1` with every sector disposition and reconstructible
local/global mappings.
