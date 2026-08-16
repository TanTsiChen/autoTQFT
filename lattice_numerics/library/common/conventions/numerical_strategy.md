# Numerical Strategy and Bound Semantics

Every finite bound is classified as one of:

- `physical_scope`: part of the declared finite problem;
- `lossless_transform`: an exact representation or theorem-backed routing
  bound;
- `search_control`: a proposer or optimizer control whose miss proves nothing;
  or
- `operational_stop`: a time, memory, iteration, or resource stop.

Only the first two classes may support a completeness statement directly. A
successful search control supports only the independently validated artifact
it found. A search miss or operational stop yields a nonterminal status.

Numerical tolerances state their quantity, norm, units or scale convention,
purpose, and source. They never migrate silently from a benchmark oracle into a
solver or optimizer. Accuracy and evidence requirements are not weakened to
fit a resource profile.
