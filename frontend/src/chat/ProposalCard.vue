<script setup lang="ts">
/**
 * A design change prepared by prnter. Nothing changes until the customer clicks Apply; then the
 * change goes through the normal design API (validated again, revision-checked) and can be undone.
 */
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { api, ApiError } from '../api/http'
import type { Design } from '../api/types'
import { useOpenDesign } from '../stores/openDesign'
import type { Change, Proposal } from './sse'

const props = defineProps<{ proposal: Proposal }>()
const { t, te } = useI18n()
const openDesign = useOpenDesign()

type State = 'idle' | 'busy' | 'applied' | 'undone' | 'outdated' | 'unsaved' | 'error'
const state = ref<State>('idle')
let before: Design | null = null
let after: Design | null = null

const named = (group: string, code: unknown) =>
  te(`chat.${group}.${code}`) ? t(`chat.${group}.${code}`) : String(code)
const qty = (v: unknown) =>
  Object.entries((v ?? {}) as Record<string, number>)
    .map(([size, n]) => `${size}×${n}`)
    .join(', ') || '—'

function label(c: Change): string {
  if (c.field === 'color_code') {
    return t('chat.proposal.color', { from: named('colors', c.from), to: named('colors', c.to) })
  }
  if (c.field === 'quantities') return t('chat.proposal.quantities', { from: qty(c.from), to: qty(c.to) })
  const m = /^placements\.(\d+)\.(area|method)$/.exec(c.field)
  if (m) {
    const n = Number(m[1]) + 1
    if (m[2] === 'area') {
      return t('chat.proposal.area', { n, from: named('areas', c.from), to: named('areas', c.to) })
    }
    return t('chat.proposal.method', { n, from: t(`designer.${c.from}`), to: t(`designer.${c.to}`) })
  }
  return c.field
}

const url = () => `/designs/${props.proposal.design_id}`

async function apply() {
  if (openDesign.dirty && openDesign.designId === props.proposal.design_id) {
    state.value = 'unsaved' // never overwrite edits the customer has not saved
    return
  }
  state.value = 'busy'
  try {
    const current = await api<Design>(url())
    if (current.revision !== props.proposal.expected_revision) {
      state.value = 'outdated'
      return
    }
    after = await api<Design>(url(), {
      method: 'PATCH',
      json: { expected_revision: current.revision, document: props.proposal.document },
    })
    before = current
    openDesign.markApplied(after)
    state.value = 'applied'
  } catch (e) {
    state.value = e instanceof ApiError && e.status === 409 ? 'outdated' : 'error'
  }
}

async function undo() {
  if (!before || !after) return
  state.value = 'busy'
  try {
    const restored = await api<Design>(url(), {
      method: 'PATCH',
      json: { expected_revision: after.revision, document: before.document },
    })
    openDesign.markApplied(restored)
    state.value = 'undone'
  } catch (e) {
    state.value = e instanceof ApiError && e.status === 409 ? 'outdated' : 'error'
  }
}
</script>

<template>
  <div class="mt-2 rounded-lg border border-neutral-300 bg-white p-2 text-xs" data-testid="chat-proposal">
    <div class="font-semibold">{{ t('chat.proposal.title') }}</div>
    <ul class="my-1 list-disc pl-4">
      <li v-for="c in proposal.changes" :key="c.field">{{ label(c) }}</li>
    </ul>
    <div class="flex items-center gap-2">
      <button
        v-if="state === 'applied'"
        class="rounded border border-neutral-400 px-2 py-1"
        data-testid="proposal-undo"
        @click="undo"
      >
        {{ t('chat.proposal.undo') }}
      </button>
      <button
        v-else-if="state !== 'undone' && state !== 'outdated'"
        class="rounded bg-coral px-2 py-1 text-white hover:bg-coral-dark disabled:opacity-40"
        :disabled="state === 'busy'"
        data-testid="proposal-apply"
        @click="apply"
      >
        {{ t('chat.proposal.apply') }}
      </button>
      <span v-if="!['idle', 'busy'].includes(state)" role="status" data-testid="proposal-status">
        {{ t(`chat.proposal.${state}`) }}
      </span>
    </div>
  </div>
</template>
