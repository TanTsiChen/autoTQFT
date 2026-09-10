/** Credential boundary tests use synthetic, unsigned tokens and no network. */
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { homedir, tmpdir } from 'node:os'
import { join } from 'node:path'
import { Context } from '@deepseek-ai/cordis'
import { credentialKey, credentialRef } from '@deepseek-ai/dsh-credentials'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { CodexHomeCredentials, localCodexHome, readCodexGrant } from '../src/codex-home-auth.js'
import { routes } from '../src/launch.js'

const roots: string[] = []
const CODEX = credentialKey('llm-pi-ai', 'openai-codex')
const REFRESH = 'fixture-refresh-must-stay-private'
const ID = 'fixture-id-must-stay-private'
const API = 'fixture-api-key-must-not-be-used'
const token = (exp = Math.floor(Date.now() / 1000) + 3600) => ['fixture', Buffer.from(JSON.stringify({ exp, 'https://api.openai.com/auth': { chatgpt_account_id: 'fixture-account' } })).toString('base64url'), 'unsigned'].join('.')

function fixture(access = token()) {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-auth-test-'))
  roots.push(root)
  const home = join(root, 'local-home')
  mkdirSync(home)
  const raw = JSON.stringify({ auth_mode: 'chatgpt', OPENAI_API_KEY: API, tokens: { access_token: access, refresh_token: REFRESH, id_token: ID } })
  writeFileSync(join(home, 'auth.json'), raw)
  return { home, raw, access }
}

afterEach(() => { vi.unstubAllEnvs(); for (const root of roots.splice(0)) rmSync(root, { recursive: true, force: true }) })

describe('read-only local Codex authentication', () => {
  it('uses an explicit home, then CODEX_HOME, then the standard local home', () => {
    expect(localCodexHome({ AUTOTQFT_CODEX_HOME: '/fixture/selected', CODEX_HOME: '/fixture/current' })).toBe('/fixture/selected')
    expect(localCodexHome({ CODEX_HOME: '/fixture/current' })).toBe('/fixture/current')
    expect(localCodexHome({})).toBe(join(homedir(), '.codex'))
    expect(localCodexHome({ AUTOTQFT_CODEX_HOME: '~/fixture' })).toBe(join(homedir(), 'fixture'))
  })

  it('provides only a short-lived access grant to the native Codex provider, reopening after renewal', async () => {
    const { home, raw, access } = fixture()
    const ctx = new Context()
    const service = new CodexHomeCredentials(ctx, home)
    try {
      const grant = await ctx.credentials.readRecord(CODEX)
      expect(grant).toMatchObject({ kind: 'grant', payload: { type: 'oauth', access, refresh: '' } })
      expect(JSON.stringify(grant)).not.toMatch(new RegExp(`${REFRESH}|${ID}|${API}|${home}`))
      expect(readFileSync(join(home, 'auth.json'), 'utf8')).toBe(raw)
      const renewed = token(Math.floor(Date.now() / 1000) + 7200)
      writeFileSync(join(home, 'auth.json'), JSON.stringify({ auth_mode: 'chatgpt', tokens: { access_token: renewed } }))
      expect(await service.readRecord(CODEX)).toMatchObject({ payload: { access: renewed } })
      expect(await service.readRecord(credentialKey('llm-pi-ai', 'openai'))).toBeUndefined()
      vi.stubEnv('OPENAI_API_KEY', API)
      expect(await service.resolve(credentialRef('OPENAI_API_KEY'))).toBeUndefined()
      const metadata = JSON.stringify([await service.describeRecord(CODEX), await service.listRecords()])
      expect(metadata).not.toContain(access)
      expect(metadata).not.toContain(home)
    } finally { await ctx.fiber.dispose() }
  })

  it('refuses renewal, write and logout without executing a refresh callback or changing the login', async () => {
    const { home, raw } = fixture()
    const ctx = new Context()
    const service = new CodexHomeCredentials(ctx, home)
    const mutate = vi.fn()
    try {
      for (const operation of [
        service.modifyRecord(CODEX, mutate), service.deleteRecord(CODEX),
        service.set(credentialRef('OPENAI_API_KEY'), API), service.unset(credentialRef('OPENAI_API_KEY')),
      ]) await expect(operation).rejects.toMatchObject({ code: 'CODEX_AUTH_READ_ONLY' })
      expect(mutate).not.toHaveBeenCalled()
      expect(readFileSync(join(home, 'auth.json'), 'utf8')).toBe(raw)
    } finally { await ctx.fiber.dispose() }
  })

  it('redacts unavailable and malformed input diagnostics, and never falls back to an API key', async () => {
    const { home } = fixture()
    const invalid = [REFRESH, '{}', 'null', JSON.stringify({ auth_mode: 'api_key', OPENAI_API_KEY: API }), JSON.stringify({ auth_mode: 'chatgpt', tokens: { access_token: REFRESH } }), JSON.stringify({ auth_mode: 'chatgpt', tokens: { access_token: ['fixture', Buffer.from('{"exp":"bad"}').toString('base64url'), 'unsigned'].join('.') } })]
    for (const raw of invalid) {
      writeFileSync(join(home, 'auth.json'), raw)
      await expect(readCodexGrant(home)).rejects.toMatchObject({ code: 'CODEX_AUTH_INVALID' })
      const error = await readCodexGrant(home).catch(e => e as Error)
      expect(String(error)).not.toMatch(new RegExp(`${REFRESH}|${API}|${home}`))
    }
    rmSync(join(home, 'auth.json'))
    await expect(readCodexGrant(home)).rejects.toMatchObject({ code: 'CODEX_AUTH_UNAVAILABLE' })
  })

  it('fails before network refresh when the access token is expired or about to expire', async () => {
    for (const delta of [-60, 60, 300]) {
      const { home, raw } = fixture(token(Math.floor(Date.now() / 1000) + delta))
      await expect(readCodexGrant(home)).rejects.toMatchObject({ code: 'CODEX_AUTH_EXPIRED' })
      expect(readFileSync(join(home, 'auth.json'), 'utf8')).toBe(raw)
    }
  })

  it('uses the native Codex route without copying ambient relay endpoints or credentials into settings', () => {
    vi.stubEnv('ANTHROPIC_BASE_URL', 'https://relay.invalid')
    vi.stubEnv('AUTOTQFT_CODEX_BASE_URL', 'https://relay.invalid')
    vi.stubEnv('OPENAI_API_KEY', API)
    vi.stubEnv('AUTOTQFT_CODEX_HOME', '/fixture/private-home')
    const codex = routes('openai-codex', 'operator-selected-model', 'max')
    expect(codex).toEqual({ 'openai-codex': { models: [{ id: 'operator-selected-model', reasoningEfforts: { max: 'max' } }] } })
    expect(routes('relay-openai', 'relay-model')['relay-openai']).toMatchObject({ apiKeyEnv: 'OPENAI_API_KEY', baseURL: 'https://relay.invalid' })
  })
})
