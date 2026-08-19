# Transactional Output Contract

Canonical outputs are written to temporary files on the same filesystem as
their destinations. Before replacement, mechanically read back and validate
schema, finite values, shapes, counts, ordering, parent hashes, JSON/HDF5
dataset agreement, and repository-relative paths.

Replace a canonical multi-file set only after the complete temporary set
passes. Preserve a recoverable prior set until all replacements and a final
readback succeed; restore it on failure. Checkpoints use independent
recoverable transactions. Append-only logs are not subjected to final-result
replacement semantics.

After successful readback, compute canonical payload hashes and seal the raw
artifact. A later benchmark, quality report, or interpretation is a separate
child artifact and cannot mutate the sealed parent.
