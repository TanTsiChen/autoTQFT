/**
 * Local test authentication through an existing Codex ChatGPT login. This
 * read-only DSH credential provider supplies pi-ai's native Codex transport;
 * it imports neither Codex instructions/settings nor its agent runtime.
 */
import { readFile } from 'node:fs/promises'
import { homedir } from 'node:os'
import { join, resolve } from 'node:path'
import type { Context } from '@deepseek-ai/cordis'
import { CredentialProvider, credentialKey } from '@deepseek-ai/dsh-credentials'
import type { CredentialKey, CredentialRecord, CredentialRef } from '@deepseek-ai/dsh-credentials'

export const name = 'autotqft-codex-home-auth'
const CODEX = credentialKey('llm-pi-ai', 'openai-codex')
const REFRESH_WINDOW_MS = 330_000 // pi-ai refreshes inside five minutes; leave a margin.

/** No local account names or precedence rules beyond an explicit home override. */
export function localCodexHome(env: NodeJS.ProcessEnv = process.env): string {
  const configured = env.AUTOTQFT_CODEX_HOME || env.CODEX_HOME || join(homedir(), '.codex')
  return resolve(configured === '~' ? homedir() : configured.startsWith('~/') ? join(homedir(), configured.slice(2)) : configured)
}

/** Errors intentionally exclude file paths, parser excerpts, tokens and causes. */
export class CodexAuthError extends Error {
  constructor(readonly code: 'CODEX_AUTH_UNAVAILABLE' | 'CODEX_AUTH_INVALID' | 'CODEX_AUTH_EXPIRED' | 'CODEX_AUTH_READ_ONLY') {
    super({
      CODEX_AUTH_UNAVAILABLE: 'Cannot read the selected local Codex home auth.json; use a file-based Codex ChatGPT login.',
      CODEX_AUTH_INVALID: 'The selected local Codex auth.json is not a usable ChatGPT login.',
      CODEX_AUTH_EXPIRED: 'The selected Codex access token needs renewal. Refresh that login with Codex before retrying.',
      CODEX_AUTH_READ_ONLY: 'Local Codex authentication is read-only; manage the login with Codex outside this run.',
    }[code])
    this.name = 'CodexAuthError'
  }
}

/** Reopen on every request so a Codex-managed renewal reaches the next call. */
export async function readCodexGrant(home: string): Promise<CredentialRecord> {
  let raw: string
  try { raw = await readFile(join(home, 'auth.json'), 'utf8') }
  catch { throw new CodexAuthError('CODEX_AUTH_UNAVAILABLE') }
  let access: string
  let expires: number
  try {
    const auth = JSON.parse(raw)
    access = auth.tokens?.access_token
    if (auth.auth_mode !== 'chatgpt' || typeof access !== 'string' || !/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(access)) throw new Error()
    const claims = JSON.parse(Buffer.from(access.split('.')[1]!, 'base64url').toString('utf8'))
    const account = claims['https://api.openai.com/auth']?.chatgpt_account_id
    if (typeof account !== 'string' || account.length === 0 || typeof claims.exp !== 'number' || !Number.isFinite(claims.exp)) throw new Error()
    expires = claims.exp * 1000
  } catch { throw new CodexAuthError('CODEX_AUTH_INVALID') }
  if (expires <= Date.now() + REFRESH_WINDOW_MS) throw new CodexAuthError('CODEX_AUTH_EXPIRED')
  // No refresh token or id token crosses into DSH. modifyRecord refuses before
  // invoking pi-ai's refresh callback, including an expiry race after this read.
  return { kind: 'grant', payload: { type: 'oauth', access, expires, refresh: '' } }
}

/** Credential-plane service only: no tools, writable store or API-key fallback. */
export class CodexHomeCredentials extends CredentialProvider {
  readonly readRecord: (key: CredentialKey) => Promise<CredentialRecord | undefined>
  constructor(ctx: Context, home: string) {
    super(ctx)
    // Cordis exposes services through a proxy. Capture the path in a closure
    // rather than serializable state or a private field on the proxied receiver.
    this.readRecord = async key => key === CODEX ? readCodexGrant(home) : undefined
  }
  async resolve(_ref: CredentialRef) { return undefined }
  async describe(_ref: CredentialRef) { return { configured: false, writable: false } }
  async set(_ref: CredentialRef, _value: string): Promise<void> { throw new CodexAuthError('CODEX_AUTH_READ_ONLY') }
  async unset(_ref: CredentialRef): Promise<void> { throw new CodexAuthError('CODEX_AUTH_READ_ONLY') }
  async describeRecord(key: CredentialKey) {
    return { configured: (await this.readRecord(key)) !== undefined, writable: false, ...key === CODEX ? { kind: 'grant' as const } : {} }
  }
  async listRecords() { return [{ key: CODEX, kind: 'grant' as const }] }
  async modifyRecord(_key: CredentialKey, _mutate: (current: CredentialRecord | undefined) => Promise<CredentialRecord | undefined>): Promise<CredentialRecord | undefined> {
    throw new CodexAuthError('CODEX_AUTH_READ_ONLY')
  }
  async deleteRecord(_key: CredentialKey): Promise<void> { throw new CodexAuthError('CODEX_AUTH_READ_ONLY') }
}

export function apply(ctx: Context): void { new CodexHomeCredentials(ctx, localCodexHome()) }
