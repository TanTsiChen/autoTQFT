/** Exercise native image reads across two interruptions; no scientific assertion. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class ImageResumeMock extends LlmAdapter {
  step = 0
  constructor(attachments) { super(); this.attachments = attachments }
  async resolveModel(provider, model) { return { provider, id: model, name: model, inputModalities: ['text', 'image'] } }
  async *stream(options) {
    const stage = process.env.AUTOTQFT_MOCK_IMAGE_RESUME ?? 'original'
    const images = options.messages.flatMap(m => m.content.flatMap(b => b.type === 'tool-result' ? b.content : [b]))
      .filter(b => b.type === 'image')
    for (const image of images) await this.attachments.readImage(image.attachment)
    if (stage !== 'original' || this.step++ > 0) {
      if (images.length !== 3) throw new Error('Original image context is incomplete')
      if (process.env.AUTOTQFT_MOCK_IMAGE_LIMIT === 'bytes' ?
          !images.every(image => image.attachment.bytes > 131072) :
          !images.every(image => image.attachment.originalDimensions !== undefined))
        throw new Error('Control did not exercise normalized images')
      if (stage !== 'completed') throw new Error('Controlled interruption after native image reads')
      yield { type: 'block-start', index: 0, blockType: 'text' }
      yield { type: 'text-delta', index: 0, text: 'Original image context recovered twice.' }
      yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Original image context recovered twice.' } }
      yield { type: 'finish', reason: { kind: 'stop' } }
      return
    }
    // Duplicate references share one object; a second page exercises distinct objects.
    for (const [index, page] of [0, 0, 1].entries()) {
      const id = ToolCallId(`image-resume-${index}`), name = 'autotqft_lattice_proposal_read'
      const args = JSON.stringify({ resource: 'inputs/diagram.pdf', pdf_page: page, dpi: 72 })
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: args }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: args } }
    }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-image-resume'
export const inject = ['llm', 'attachments']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new ImageResumeMock(ctx.get('attachments'))) }
