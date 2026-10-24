/** Retained inference facts, shared by ordinary-file and Worker hosts. */
import { resolveRetryPolicy, type LlmFailure } from '@deepseek-ai/dsh-llm'

const retry = resolveRetryPolicy(undefined, 'research inference recovery')
// Selected transport/service closures, using the IANA close-code meanings.
// This host permits bounded re-entry; protocol, payload, policy, TLS and
// application-specific failures still require operator attention.
const reconnectable = new Set([1000, 1001, 1005, 1006, 1011, 1012, 1013, 1014])

function identifier(value: unknown, limit: number): string | undefined {
  return typeof value === 'string' && value.length <= limit
    && /^[A-Za-z0-9][A-Za-z0-9_.:-]*(?![\s\S])/.test(value) ? value : undefined
}

// providerCode is optional in newer DSH failures. Keep compatibility with the
// pinned runtime while receiving this fact without reclassifying its value.
export function inferenceFailure(failure: LlmFailure & { providerCode?: unknown }) {
  const legacyUnclassified = failure.code === 'PI_AI_ERROR' && failure.status === undefined
    && !Object.hasOwn(failure, 'providerCode')
  // The pinned pi-ai stream parser emits this error only when the socket closes
  // before response completion; normal completed closure is not a failure.
  // Its DSH adapter drops the structured close event. Recognize only the exact
  // undecorated diagnostic, not report text or arbitrary PI_AI_ERROR messages.
  // Preserve the original code and a safe typed cause, never raw diagnostics.
  const match = legacyUnclassified
    ? /^WebSocket closed (\d{4})$/.exec(failure.message) : null
  const closeCode = match === null ? null : Number(match[1])
  // This provider overload also arrives without a classified code or HTTP
  // status. Match the observed complete diagnostic, never a substring that
  // could reclassify an authentication, quota or unrelated request failure.
  const overloaded = legacyUnclassified
    && failure.message === 'Codex error: Our servers are currently overloaded. Please try again later.'
  const cause = overloaded ? { kind: 'service_overload' as const } : closeCode === null ? undefined : {
    kind: 'incomplete_response' as const, transport: 'websocket' as const, close_code: closeCode,
  }
  const retryCode = overloaded ? 'SERVER'
    : closeCode !== null && reconnectable.has(closeCode) ? 'TRANSPORT' : failure.code
  const providerCode = identifier(failure.providerCode, 128)
  const requestId = identifier(failure.requestId, 256)
  return { code: failure.code, status: failure.status,
    retryable: retry.mode === 'normal' && retry.retryableCodes.includes(retryCode),
    ...(providerCode === undefined ? {} : { provider_code: providerCode }),
    ...(requestId === undefined ? {} : { request_id: requestId }),
    retry_after_ms: failure.providerRetryAfterMs, ...(cause === undefined ? {} : { cause }) }
}
