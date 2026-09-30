/** Retain native tool images and restore their original session dependencies. */
import { createHash } from 'node:crypto'
import { existsSync, lstatSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import type { AttachmentStore, ImageAttachmentRef } from '@deepseek-ai/dsh-attachment'
import type { SessionEvent } from '@deepseek-ai/dsh-session'

interface ImageBinding { resource: string; sha256: string; byte_count: number }
interface PdfPageImages {
  pdf_attachment: ImageAttachmentRef
  rendered_image: ImageBinding
  attachment_image: ImageBinding
}

export const imageExtensions = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/gif': 'gif' } as const

/** One archive writer for fresh tool returns and inherited session images. */
export function retainSessionImage(root: string, bytes: Uint8Array, extension: string, expected?: ImageBinding): ImageBinding {
  const digest = createHash('sha256').update(bytes).digest('hex')
  const resource = `session/images/${digest}.${extension}`
  if (expected && (resource !== expected.resource || digest !== expected.sha256 || bytes.length !== expected.byte_count))
    throw new Error('Retained session image differs from its recorded byte binding')
  const path = join(root, resource)
  mkdirSync(join(root, 'session/images'), { recursive: true })
  if (existsSync(path)) {
    if (!lstatSync(path).isFile() || lstatSync(path).nlink !== 1 || !readFileSync(path).equals(Buffer.from(bytes)))
      throw new Error('Retained session image bytes changed')
  } else writeFileSync(path, bytes, { flag: 'wx' })
  return { resource, sha256: digest, byte_count: bytes.length }
}

/** Restore only images bound by the validated transcript, before starting inference. */
export async function restoreSessionImages(attachments: AttachmentStore | undefined, previousRoot: string,
  root: string, events: readonly SessionEvent[]): Promise<void> {
  const retained = new Map<string, ImageBinding>()
  const restored = new Map<string, ImageAttachmentRef>()
  const restoreBytes = (binding: ImageBinding): Buffer | undefined => {
    const match = /^session\/images\/([a-f0-9]{64})\.(png|jpg|webp|gif)$/.exec(binding?.resource)
    if (!match || match[1] !== binding.sha256 || !Number.isSafeInteger(binding.byte_count) || binding.byte_count < 1)
      throw new Error('Retained session image has an invalid byte binding')
    const seen = retained.get(binding.resource)
    if (seen) {
      if (seen.sha256 !== binding.sha256 || seen.byte_count !== binding.byte_count)
        throw new Error('Retained session image has conflicting byte bindings')
      return undefined
    }
    const path = join(previousRoot, binding.resource)
    if (!existsSync(path) || !lstatSync(path).isFile() || lstatSync(path).nlink !== 1)
      throw new Error(`Retained session image is missing or not an independent file: ${binding.resource}`)
    const bytes = readFileSync(path)
    retainSessionImage(root, bytes, match[2]!, binding)
    retained.set(binding.resource, binding)
    return bytes
  }
  for (const event of events) {
    if (event.type !== 'tool/result') continue
    for (const result of event.data.message.content) {
      if (result.type !== 'tool-result') continue
      const images = result.content.filter(block => block.type === 'image')
      if (images.length === 0) continue
      if (attachments === undefined) throw new Error('Session image recovery requires the native attachment service')
      const metadata = result.content.filter(block => block.type === 'text').flatMap(block => {
        try { return [JSON.parse(block.text) as PdfPageImages | null] } catch { return [] }
      })
      for (const image of images) {
        const ref = image.attachment
        const page = metadata.find(value => value?.pdf_attachment?.attachmentId === ref.attachmentId)
        if (!page) throw new Error('Session image has no retained tool-result binding')
        restoreBytes(page.rendered_image)
        const normalized = restoreBytes(page.attachment_image)
        let stored = restored.get(ref.attachmentId)
        if (stored === undefined) {
          stored = await attachments.saveImage({
            data: normalized ?? readFileSync(join(root, page.attachment_image.resource)),
            mediaType: ref.mediaType, ...(ref.name === undefined ? {} : { name: ref.name }),
          })
          restored.set(ref.attachmentId, stored)
        }
        // Re-admit already normalized bytes, preserving the original reference,
        // including per-view name/originalDimensions, in the unchanged transcript.
        if (stored.attachmentId !== ref.attachmentId || stored.mediaType !== ref.mediaType ||
            stored.bytes !== ref.bytes || stored.width !== ref.width || stored.height !== ref.height)
          throw new Error('Restored session image differs from its original attachment reference')
      }
    }
  }
}
