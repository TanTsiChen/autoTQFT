# Artifact Provenance

Every canonical artifact binds:

- artifact type and schema version;
- run and producer workflow/stage identity;
- method, implementation identity/version/source hash, and registry status;
- tracked environment declaration;
- exact model snapshot content hash;
- all direct parent artifact identifiers, repository-relative paths, and
  hashes;
- numerical controls with bound roles;
- status and limitations; and
- repository-relative payload paths, media types, roles, and hashes.

Parent hashes form a directed acyclic graph. A child is invalid when a parent
is missing, has different canonical bytes, or failed a required validation
gate. Content hashes address bytes; scientific equivalence still follows the
artifact-specific convention and cannot be inferred from similar filenames or
metadata.

Large numerical payloads remain in HDF5. JSON stores compact provenance,
mappings, dataset locators, shapes, and diagnostics. Dataset declarations bind
JSON mirrors by JSON Pointer when compact values are duplicated. A validation
artifact mechanically checks HDF5 type, shape, hash, and bound values against
the JSON metadata.
