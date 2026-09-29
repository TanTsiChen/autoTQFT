# Authoring a dsh plugin or bundle (condensed from `docs/user/develop/basic/publish.md`, `docs/cordis-tutorial/01-first-plugin.md`, `07-into-the-harness.md`, `docs/cookbook/adding-a-package.md`, `docs/cookbook/adding-a-tool.md` at `dsh-v0.1.2-rc.1`)

autoTQFT authors **out-of-tree bundles** (installed into a profile), not
in-repo `packages/*` workspaces. The in-repo invariants are listed last for
completeness only.

## Out-of-tree bundle

Use the actual [bundle manifest](../../../../integrations/dsh/packages/bundle/package.json)
and [patch](../../../../integrations/dsh/packages/bundle/cordis.patch.yml).
The patch mounts `@autotqft/dsh-bundle/worker`, `/tools`, `/policy` and
`/accounting`; it does not launch an MCP server or a hooks bridge. The
[tools](../../../../integrations/dsh/packages/bundle/src/tools.ts) derive the
public program verbs and reach the Python scientific owners through the
[worker](../../../../integrations/dsh/packages/bundle/src/worker.ts).
The [policy](../../../../integrations/dsh/packages/bundle/src/policy.ts)
owns request restrictions, not mathematical acceptance. Extend an existing
program when that serves the scientific need; a new program does not by
itself require another host plugin or adapter.

For project setup, use the
[operator guide](../../../../integrations/dsh/docs/OPERATOR_GUIDE.md).
For an independently justified new bundle, the
[pinned upstream tutorial](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/docs/user/develop/basic/publish.md)
owns its generic packaging and installation example. A package without
`dsh.bundle` installs as a plain library and activates no layer. Overrides
by row `id` must restate the whole `config`.

## Plugin module conventions

Rules: named exports only for function plugins (no default export);
`inject` names required services, `ctx.get(name)` reads optional ones; every
registration through `ctx.on`/`ctx.effect`/registry `register()` returns a
disposer; waterfall listeners call `next()` unless they own the decision;
deployment-varying values are validated `Config` fields (schemastery), not
constants; misconfiguration fails loud at load.

## Tool definition contract (`defineTool`)

```ts
ctx.tools.register(defineTool({
  name: 'read_file',
  description: 'Read a file from disk.',
  parameters: { path: { type: 'string', required: true, description: 'Absolute path' }, limit: { type: 'number' } },
  output: { schema: { type: 'string' }, render: (_args, value) => [{ type: 'text', text: value }] },
  async execute(args, exec) { return readFile(args.path, { encoding: 'utf8', signal: exec.signal }) },
}))
```

Args are validated before `execute`; return exactly the canonical value;
throw for infrastructure failures; honor `exec.signal`; keep presenters pure;
background work goes through `ctx.jobs.start()`. For a package shipped in
the dsh repository, also register it in `scripts/gen-tool-catalog.ts`.

## Loading a local plugin without packaging

```yaml
# extra.patch.yml
- insert:
    - id: greet
      name: ./greet-tool.ts
```

`dsh --profile web --patch ./extra.patch.yml`; relative names resolve beside
the patch file. From a source checkout the Cordis tutorial launcher is
`node --import tsx ../../vendor/cordis/bin.js` over a `cordis.yml`.

## In-repo workspace package invariants (only if contributing upstream)

`packages/<group>/<pkg>/` with `package.json` (`private: true`, root version,
`type: module`, `main: lib/index.js`, `types: lib/types/index.d.ts`,
`exports["."]` types/default into `lib`, `@deepseek-ai/cordis` in both
peer and dev dependencies, dsh peers mirrored in dev,
`@deepseek-ai/schemastery` in dependencies when Config is used, `files`
exactly the emitted artifacts), `tsconfig.json` extending
`../../../tsconfig.base.json`, `src/index.ts`, bilingual README triplet.
Register in exactly one of `tsconfig.host.json` or `tsconfig.client.json`.
Every non-trivial change needs an Agent Note under `.agents/notes/`.
Verification: `pnpm run doc-sync`, `constraints`, `typecheck`, `lint`,
`build`, `hygiene`; tests by surface (`test`, `test:coverage` per-file 100%,
`test:e2e` with `DEEPSEEK_API_KEY`, `test:snapshot`, `test:web`).
