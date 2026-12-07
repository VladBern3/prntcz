<script setup lang="ts">
/**
 * prnter chat, bottom-right. Answers stream over SSE; text is rendered as plain text only
 * (model output is untrusted: no v-html, no markdown-to-HTML).
 */
import { nextTick, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { api, ApiError } from '../api/http'
import { useOpenDesign } from '../stores/openDesign'
import { useSession } from '../stores/session'
import ProposalCard from './ProposalCard.vue'
import { type Proposal, type Source, streamChat } from './sse'

interface Msg {
  role: 'user' | 'assistant'
  content: string
  pending?: boolean
  sources?: Source[]
  proposals?: Proposal[]
  tool?: string // tool currently running, shown while there is no text yet
}

const MAX_CHARS = 2000
const STORAGE_KEY = 'prnter.conversation'
const KNOWN_ERRORS = ['busy', 'unavailable', 'not_configured', 'rate_limited', 'conversation_full', 'too_long']

const { t, te } = useI18n()
const session = useSession()
const openDesign = useOpenDesign()

const open = ref(false)
const messages = ref<Msg[]>([])
const input = ref('')
const busy = ref(false)
const error = ref<string | null>(null)
const log = ref<HTMLElement | null>(null)
let conversationId: string | null = localStorage.getItem(STORAGE_KEY)
let loaded = false
let controller: AbortController | null = null

function scrollDown() {
  void nextTick(() => {
    if (log.value) log.value.scrollTop = log.value.scrollHeight
  })
}

async function newConversation(): Promise<string> {
  await session.ensure()
  const { id } = await api<{ id: string }>('/chat/sessions', { method: 'POST' })
  conversationId = id
  localStorage.setItem(STORAGE_KEY, id)
  return id
}

function resetConversation() {
  conversationId = null
  localStorage.removeItem(STORAGE_KEY)
  messages.value = []
  error.value = null
}

async function toggle() {
  open.value = !open.value
  if (!open.value || loaded) return
  loaded = true
  if (!conversationId) return
  try {
    await session.ensure()
    const history = await api<Msg[]>(`/chat/sessions/${conversationId}/messages`)
    messages.value = history.map(({ role, content, sources, proposals }) => ({ role, content, sources, proposals }))
    scrollDown()
  } catch {
    resetConversation() // expired session or another account: start fresh
  }
}

function errorKey(e: unknown): string {
  const code =
    e instanceof ApiError
      ? e.status === 429
        ? 'rate_limited'
        : e.status === 422
          ? 'too_long'
          : (e.detail as { code?: string } | null)?.code
      : undefined
  return code && KNOWN_ERRORS.includes(code) ? code : 'generic'
}

async function send() {
  const text = input.value.trim()
  if (!text || busy.value) return
  busy.value = true
  error.value = null
  input.value = ''
  messages.value.push({ role: 'user', content: text })
  messages.value.push({ role: 'assistant', content: '', pending: true })
  const reply = messages.value[messages.value.length - 1]! // reactive proxy: mutations render
  scrollDown()
  controller = new AbortController()
  try {
    await run(text, reply, controller.signal, true)
  } catch (e) {
    if (!(e instanceof DOMException && e.name === 'AbortError')) error.value = errorKey(e)
  } finally {
    reply.pending = false
    reply.tool = undefined
    if (!reply.content) messages.value.splice(messages.value.indexOf(reply), 1)
    busy.value = false
    controller = null
    scrollDown()
  }
}

async function run(text: string, reply: Msg, signal: AbortSignal, canRetry: boolean) {
  const id = conversationId ?? (await newConversation())
  try {
    for await (const ev of streamChat(id, text, signal, openDesign.designId)) {
      if (ev.type === 'sources') {
        reply.sources = ev.data.sources
      } else if (ev.type === 'tool') {
        reply.tool = ev.data.name
      } else if (ev.type === 'design_patch_proposed') {
        reply.proposals = [...(reply.proposals ?? []), ev.data]
      } else if (ev.type === 'delta') {
        reply.content += ev.data.text
        scrollDown()
      } else if (ev.type === 'done') {
        reply.content = ev.data.text // authoritative (e.g. a refused partial is replaced)
      } else if (ev.type === 'error') {
        error.value = KNOWN_ERRORS.includes(ev.data.code) ? ev.data.code : 'generic'
      }
    }
  } catch (e) {
    // Conversation gone (logout) or prompt version changed: start a new one and resend once.
    const code = e instanceof ApiError ? (e.detail as { code?: string } | null)?.code : undefined
    if (canRetry && e instanceof ApiError && (e.status === 404 || code === 'conversation_outdated')) {
      resetConversation()
      messages.value.push({ role: 'user', content: text }, reply)
      return run(text, reply, signal, false)
    }
    throw e
  }
}

function stop() {
  controller?.abort()
}

function onKey(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    void send()
  }
}
</script>

<template>
  <div class="fixed right-4 bottom-4 z-50 flex flex-col items-end gap-3">
    <section
      v-if="open"
      class="flex h-[32rem] max-h-[80vh] w-[22rem] max-w-[calc(100vw-2rem)] flex-col overflow-hidden rounded-2xl border border-neutral-200 bg-white shadow-2xl"
      :aria-label="t('chat.title')"
      data-testid="chat-panel"
    >
      <header class="flex items-center gap-2 bg-neutral-900 px-4 py-3 text-white">
        <div class="flex-1">
          <div class="font-bold">{{ t('chat.title') }}</div>
          <div class="text-xs text-neutral-300">{{ t('chat.subtitle') }}</div>
        </div>
        <button class="text-xs text-neutral-300 hover:text-white" :disabled="busy" @click="resetConversation">
          {{ t('chat.newChat') }}
        </button>
        <button class="px-1 text-lg leading-none" :aria-label="t('chat.close')" @click="toggle">×</button>
      </header>

      <div ref="log" class="flex-1 space-y-3 overflow-y-auto p-4 text-sm" aria-live="polite" data-testid="chat-log">
        <p class="rounded-xl bg-neutral-100 px-3 py-2">{{ t('chat.greeting') }}</p>
        <div
          v-for="(m, i) in messages"
          :key="i"
          class="rounded-xl px-3 py-2 break-words"
          :class="m.role === 'user' ? 'ml-8 bg-neutral-900 text-white' : 'mr-8 bg-neutral-100'"
          :data-role="m.role"
        >
          <span class="whitespace-pre-wrap">{{ m.content }}</span>
          <span v-if="m.pending && !m.content && m.tool" class="text-neutral-500" data-testid="chat-tool">
            {{ te(`chat.tools.${m.tool}`) ? t(`chat.tools.${m.tool}`) : t('chat.tools.default') }}
          </span>
          <span v-if="m.pending" class="animate-pulse">▍</span>
          <span
            v-if="m.sources?.length && !m.pending"
            class="mt-2 block border-t border-neutral-200 pt-1 text-[11px] text-neutral-500"
            data-testid="chat-sources"
          >
            {{ t('chat.sources') }}:
            <span v-for="s in m.sources" :key="s.id" class="block">{{ s.title }} — {{ s.question }}</span>
          </span>
          <ProposalCard v-for="p in m.proposals ?? []" :key="p.proposal_id" :proposal="p" />
        </div>
        <p v-if="error" class="text-red-700" role="alert" data-testid="chat-error">{{ t(`chat.errors.${error}`) }}</p>
      </div>

      <form class="border-t border-neutral-200 p-3" @submit.prevent="send">
        <div class="flex items-end gap-2">
          <textarea
            v-model="input"
            rows="2"
            :maxlength="MAX_CHARS"
            :placeholder="t('chat.placeholder')"
            class="flex-1 resize-none rounded-lg border border-neutral-300 px-3 py-2 text-sm"
            name="message"
            @keydown="onKey"
          />
          <button
            v-if="busy"
            type="button"
            class="rounded-lg border border-neutral-300 px-3 py-2 text-sm"
            data-testid="chat-stop"
            @click="stop"
          >
            {{ t('chat.stop') }}
          </button>
          <button
            v-else
            type="submit"
            class="rounded-lg bg-neutral-900 px-3 py-2 text-sm text-white disabled:opacity-40"
            :disabled="!input.trim()"
          >
            {{ t('chat.send') }}
          </button>
        </div>
        <p class="mt-2 text-[11px] text-neutral-500">{{ t('chat.disclaimer') }}</p>
      </form>
    </section>

    <button
      class="flex h-14 items-center gap-2 rounded-full bg-neutral-900 px-5 font-bold text-white shadow-lg hover:bg-neutral-700"
      :aria-label="open ? t('chat.close') : t('chat.open')"
      :aria-expanded="open"
      data-testid="chat-toggle"
      @click="toggle"
    >
      <span aria-hidden="true">💬</span> prnter
    </button>
  </div>
</template>
