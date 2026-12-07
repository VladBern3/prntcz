import { describe, expect, it } from 'vitest'

import { SSEParser } from './sse'

describe('SSEParser', () => {
  it('parses events split across arbitrary chunks', () => {
    const p = new SSEParser()
    const wire =
      'event: start\ndata: {"conversation_id":"c1"}\n\n' +
      'event: delta\ndata: {"text":"Ahoj"}\n\n' +
      'event: done\ndata: {"message_id":5,"stop_reason":"end_turn","text":"Ahoj"}\n\n'
    const events = []
    for (let i = 0; i < wire.length; i += 7) events.push(...p.feed(wire.slice(i, i + 7)))
    expect(events.map((e) => e.type)).toEqual(['start', 'delta', 'done'])
    expect(events[1]).toEqual({ type: 'delta', data: { text: 'Ahoj' } })
  })

  it('handles CRLF, comments and unknown or broken events', () => {
    const p = new SSEParser()
    const events = p.feed(
      ': keep-alive\r\n\r\n' +
        'event: other\r\ndata: {}\r\n\r\n' +
        'event: delta\r\ndata: not json\r\n\r\n' +
        'event: error\r\ndata: {"code":"busy","retryable":true}\r\n\r\n',
    )
    expect(events).toEqual([{ type: 'error', data: { code: 'busy', retryable: true } }])
  })

  it('keeps an incomplete event buffered', () => {
    const p = new SSEParser()
    expect(p.feed('event: delta\ndata: {"text":"a"}\n')).toEqual([])
    expect(p.feed('\n')).toHaveLength(1)
  })
})
