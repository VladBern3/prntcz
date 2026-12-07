/**
 * Server-Sent Events over a POST response (EventSource only supports GET without a body).
 * Mirrors backend app/api/chat.py: events start | sources | delta | tool | design_patch_proposed |
 * done | error.
 */
import { ApiError } from '../api/http'
import type { DesignDocument } from '../api/types'

export interface Source {
  id: string
  title: string
  question: string
}

export interface Change {
  field: string
  from: unknown
  to: unknown
}

/** A design change prepared by prnter. Applied only when the customer clicks Apply. */
export interface Proposal {
  proposal_id: string
  design_id: string
  expected_revision: number
  document: DesignDocument
  changes: Change[]
}

export type ChatEvent =
  | { type: 'start'; data: { conversation_id: string } }
  | { type: 'sources'; data: { sources: Source[] } }
  | { type: 'delta'; data: { text: string } }
  | { type: 'tool'; data: { name: string; ok: boolean } }
  | { type: 'design_patch_proposed'; data: Proposal }
  | { type: 'done'; data: { message_id: number; stop_reason: string; text: string } }
  | { type: 'error'; data: { code: string; retryable: boolean } }

/** Incremental parser: feed arbitrary text chunks, get complete events back. */
export class SSEParser {
  private buffer = ''

  feed(chunk: string): ChatEvent[] {
    this.buffer += chunk.replace(/\r\n?/g, '\n')
    const out: ChatEvent[] = []
    let end: number
    while ((end = this.buffer.indexOf('\n\n')) !== -1) {
      const block = this.buffer.slice(0, end)
      this.buffer = this.buffer.slice(end + 2)
      const ev = parseBlock(block)
      if (ev) out.push(ev)
    }
    return out
  }
}

const EVENTS = ['start', 'sources', 'delta', 'tool', 'design_patch_proposed', 'done', 'error']

function parseBlock(block: string): ChatEvent | null {
  let type = 'message'
  const data: string[] = []
  for (const line of block.split('\n')) {
    if (line.startsWith(':')) continue // comment / keep-alive
    const i = line.indexOf(':')
    const field = i === -1 ? line : line.slice(0, i)
    let value = i === -1 ? '' : line.slice(i + 1)
    if (value.startsWith(' ')) value = value.slice(1)
    if (field === 'event') type = value
    else if (field === 'data') data.push(value)
  }
  if (!data.length || !EVENTS.includes(type)) return null
  try {
    return { type, data: JSON.parse(data.join('\n')) } as ChatEvent
  } catch {
    return null
  }
}

/** POST a message and yield streamed events. Throws ApiError for non-2xx responses. */
export async function* streamChat(
  conversationId: string,
  content: string,
  signal?: AbortSignal,
  designId?: string | null,
): AsyncGenerator<ChatEvent> {
  const res = await fetch(`/api/v1/chat/sessions/${conversationId}/messages`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' },
    body: JSON.stringify(designId ? { content, design_id: designId } : { content }),
    credentials: 'same-origin',
    signal,
  })
  if (!res.ok || !res.body) {
    const data = res.headers.get('content-type')?.includes('json') ? await res.json() : null
    throw new ApiError(res.status, data?.detail ?? data)
  }
  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader()
  const parser = new SSEParser()
  try {
    for (;;) {
      const { value, done } = await reader.read()
      if (done) break
      yield* parser.feed(value)
    }
  } finally {
    reader.releaseLock()
  }
}
