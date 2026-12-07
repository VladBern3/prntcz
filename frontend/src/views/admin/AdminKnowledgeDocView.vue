<script setup lang="ts">
/**
 * One knowledge document as a form: sections -> question/answer pairs (M13). The server renders
 * it to the canonical Markdown, so the format the chunker needs cannot be broken here.
 * Save keeps a draft; customers get the published version until "Publish".
 */
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { onBeforeRouteLeave, useRoute } from 'vue-router'

import { api, ApiError } from '../../api/http'
import type { IndexReport, KnowledgeContent, KnowledgeDetail, KnowledgePreview, KnowledgeSection } from '../../api/types'

const LABELS = [
  'CONFIRMED',
  'PROVISIONAL',
  'REQUIRES CONFIRMATION',
  'LIVE DATA REQUIRED',
  'PROPOSED WORKFLOW',
  'GENERAL GUIDANCE',
  'GENERAL LEGAL GUIDANCE',
]

const { t, locale } = useI18n()
const route = useRoute()
const id = String(route.params.id)

const doc = ref<KnowledgeDetail | null>(null)
const content = ref<KnowledgeContent | null>(null)
const saved = ref('')
const error = ref<string | null>(null)
const notice = ref<{ ok: boolean; text: string } | null>(null)
const preview = ref<KnowledgePreview | null>(null)
const note = ref('')
const busy = ref(false)

const dirty = computed(() => content.value !== null && JSON.stringify(content.value) !== saved.value)
const published = computed(() => !!doc.value?.summary.published_at)

function take(d: KnowledgeDetail) {
  doc.value = d
  content.value = structuredClone(d.content)
  saved.value = JSON.stringify(d.content)
}

async function load() {
  try {
    take(await api<KnowledgeDetail>(`/admin/knowledge/${id}`))
  } catch (e) {
    error.value = e instanceof ApiError && e.status === 404 ? t('notFound.title') : t('admin.loadError')
  }
}
onMounted(load)

onBeforeRouteLeave(() => !dirty.value || window.confirm(t('knowledge.unsaved') + '?'))

async function run(action: () => Promise<void>) {
  busy.value = true
  notice.value = null
  try {
    await action()
  } catch (e) {
    const detail = e instanceof ApiError && typeof e.detail === 'string' ? `: ${e.detail}` : ''
    notice.value = { ok: false, text: t('knowledge.errors.generic') + detail }
  } finally {
    busy.value = false
  }
}

async function saveDraft() {
  take(await api<KnowledgeDetail>(`/admin/knowledge/${id}/draft`, { method: 'PATCH', json: content.value }))
}

const save = () =>
  run(async () => {
    await saveDraft()
    preview.value = null
    notice.value = { ok: true, text: t('knowledge.saved') }
  })

const showPreview = () =>
  run(async () => {
    if (dirty.value || !doc.value?.is_draft) await saveDraft()
    preview.value = await api<KnowledgePreview>(`/admin/knowledge/${id}/preview`, { method: 'POST' })
  })

const publish = () =>
  run(async () => {
    if (dirty.value || !doc.value?.is_draft) await saveDraft()
    const check = await api<KnowledgePreview>(`/admin/knowledge/${id}/preview`, { method: 'POST' })
    preview.value = check
    if (check.errors.length || Object.keys(check.rejected).length) return
    const r = await api<{ version: string; index: IndexReport }>(`/admin/knowledge/${id}/publish`, { json: { note: note.value } })
    note.value = ''
    preview.value = null
    await load()
    const idx = r.index.indexed ? t('knowledge.indexed', { ...r.index }) : t('knowledge.notIndexed', { error: r.index.error })
    notice.value = { ok: r.index.indexed, text: `${t('knowledge.published', { version: r.version })} ${idx}` }
  })

const discard = () => {
  if (!window.confirm(t('knowledge.discardConfirm'))) return
  return run(async () => {
    await api(`/admin/knowledge/${id}/draft`, { method: 'DELETE' })
    preview.value = null
    await load()
  })
}

const archive = () => {
  if (!window.confirm(t('knowledge.archiveConfirm'))) return
  return run(async () => {
    await api<IndexReport>(`/admin/knowledge/${id}/archive`, { method: 'POST' })
    await load()
    notice.value = { ok: true, text: t('knowledge.archived') }
  })
}

const restore = (revId: number, version: string) =>
  run(async () => {
    take(await api<KnowledgeDetail>(`/admin/knowledge/${id}/revisions/${revId}/restore`, { method: 'POST' }))
    preview.value = null
    notice.value = { ok: true, text: t('knowledge.restored', { version }) }
  })

function move<T>(list: T[], i: number, by: -1 | 1) {
  const j = i + by
  if (j < 0 || j >= list.length) return
  ;[list[i], list[j]] = [list[j]!, list[i]!]
}

const addSection = () => content.value?.sections.push({ title: '', intro: '', items: [{ question: '', answer: '' }] })
const addItem = (s: KnowledgeSection) => s.items.push({ question: '', answer: 'CONFIRMED. ' })

const date = (iso: string) =>
  new Date(iso).toLocaleString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'medium', timeStyle: 'short' })

const CHANGE_CLASS = {
  added: 'bg-emerald-100 text-emerald-800',
  changed: 'bg-sky-soft text-indigo',
  removed: 'bg-red-100 text-red-700',
  unchanged: 'bg-neutral-100 text-neutral-500',
} as const
</script>

<template>
  <main class="page max-w-6xl space-y-6">
    <RouterLink :to="{ name: 'admin-knowledge' }" class="text-sm hover:text-coral">← {{ t('knowledge.back') }}</RouterLink>
    <p v-if="error" class="text-red-700" role="alert">{{ error }}</p>

    <template v-if="doc && content">
      <header class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p class="font-mono text-sm text-neutral-500">{{ doc.summary.id }} · v{{ doc.summary.version }} · {{ t(`knowledge.status.${doc.summary.status}`) }}</p>
          <h1 class="page-title">{{ content.meta.title || '–' }}</h1>
          <p class="mt-1 text-sm" :class="doc.is_draft ? 'text-amber-700' : 'text-neutral-500'" data-testid="state">
            {{ !published ? t('knowledge.neverPublished') : doc.is_draft ? t('knowledge.editingDraft') : t('knowledge.editingLive') }}
            <strong v-if="dirty" class="ml-2 text-coral">{{ t('knowledge.unsaved') }}</strong>
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="btn-secondary text-sm" :disabled="busy || !dirty" data-testid="save" @click="save">{{ t('knowledge.save') }}</button>
          <button class="btn-secondary text-sm" :disabled="busy || (!doc.is_draft && !dirty)" data-testid="preview" @click="showPreview">{{ t('knowledge.preview') }}</button>
          <button class="btn-primary text-sm" :disabled="busy || (!doc.is_draft && !dirty)" data-testid="publish" @click="publish">{{ t('knowledge.publish') }}</button>
        </div>
      </header>

      <p v-if="notice" :class="notice.ok ? 'text-emerald-700' : 'text-red-700'" role="status" data-testid="notice">{{ notice.text }}</p>

      <section v-if="preview" class="card space-y-3 text-sm" data-testid="preview-panel">
        <h2 class="font-semibold">{{ t('knowledge.previewTitle') }}</h2>
        <div v-if="preview.errors.length" class="text-red-700" role="alert">
          <p class="font-medium">{{ t('knowledge.problems') }}</p>
          <ul class="list-disc pl-5"><li v-for="(e, i) in preview.errors" :key="i">{{ e }}</li></ul>
        </div>
        <div v-if="Object.keys(preview.rejected).length" class="text-red-700" role="alert">
          <p class="font-medium">{{ t('knowledge.rejected') }}</p>
          <ul class="list-disc pl-5">
            <li v-for="(flags, cid) in preview.rejected" :key="cid"><span class="font-mono">{{ cid }}</span> ({{ flags.join(', ') }})</li>
          </ul>
        </div>
        <ul class="space-y-1">
          <li v-for="c in preview.changes" :key="c.chunk_id" class="flex items-center gap-2">
            <span class="rounded-full px-2 py-0.5 text-xs font-semibold" :class="CHANGE_CLASS[c.change]">{{ t(`knowledge.change.${c.change}`) }}</span>
            <span :class="c.change === 'unchanged' ? 'text-neutral-500' : ''">{{ c.question }}</span>
          </li>
        </ul>
        <p class="text-neutral-500">{{ t('knowledge.toEmbed', { n: preview.to_embed }) }}</p>
      </section>

      <div class="grid items-start gap-6 lg:grid-cols-[1fr_18rem]">
        <div class="space-y-6">
          <!-- Document meta -->
          <section class="card grid gap-4 sm:grid-cols-2" data-testid="meta">
            <h2 class="font-semibold sm:col-span-2">{{ t('knowledge.meta') }}</h2>
            <label class="block text-sm sm:col-span-2">
              <span class="mb-1 block font-medium">{{ t('knowledge.fields.title') }}</span>
              <input v-model="content.meta.title" name="title" maxlength="200" class="field w-full">
            </label>
            <label class="block text-sm">
              <span class="mb-1 block font-medium">{{ t('knowledge.fields.language') }}</span>
              <select v-model="content.meta.language" name="language" class="field w-full">
                <option value="cs">čeština</option>
                <option value="en">English</option>
              </select>
            </label>
            <label class="block text-sm">
              <span class="mb-1 block font-medium">{{ t('knowledge.fields.category') }}</span>
              <input v-model="content.meta.category" name="category" pattern="[a-z][a-z0-9\-]{0,39}" class="field w-full">
            </label>
            <label class="block text-sm">
              <span class="mb-1 block font-medium">{{ t('knowledge.fields.visibility') }}</span>
              <select v-model="content.meta.visibility" name="visibility" class="field w-full">
                <option value="public">{{ t('knowledge.visibility.public') }}</option>
                <option value="internal">{{ t('knowledge.visibility.internal') }}</option>
              </select>
            </label>
            <label class="block text-sm">
              <span class="mb-1 block font-medium">{{ t('knowledge.fields.source') }}</span>
              <input v-model="content.meta.source" name="source" maxlength="300" class="field w-full">
            </label>
          </section>

          <p class="text-xs text-neutral-500">
            {{ t('knowledge.labelsHint') }}
            <span v-for="l in LABELS" :key="l" class="mr-1 inline-block rounded bg-card px-1.5 py-0.5 font-mono">{{ l }}.</span>
          </p>

          <!-- Sections with questions -->
          <section v-for="(s, si) in content.sections" :key="si" class="card space-y-4" data-testid="section">
            <div class="flex items-center gap-2">
              <input v-model="s.title" :aria-label="t('knowledge.sectionTitle')" :placeholder="t('knowledge.sectionTitle')" maxlength="200" class="field flex-1 font-semibold">
              <button class="chip" :title="t('knowledge.up')" :aria-label="t('knowledge.up')" @click="move(content.sections, si, -1)">↑</button>
              <button class="chip" :title="t('knowledge.down')" :aria-label="t('knowledge.down')" @click="move(content.sections, si, 1)">↓</button>
              <button class="chip text-red-700" :title="t('knowledge.remove')" :aria-label="t('knowledge.remove')" @click="content.sections.splice(si, 1)">✕</button>
            </div>
            <label v-if="s.intro" class="block text-sm">
              <span class="mb-1 block text-neutral-500">{{ t('knowledge.sectionIntro') }}</span>
              <textarea v-model="s.intro" rows="2" class="field w-full" />
            </label>
            <div v-for="(it, ii) in s.items" :key="ii" class="space-y-2 rounded-xl bg-card p-3" data-testid="item">
              <div class="flex items-center gap-2">
                <input v-model="it.question" :aria-label="t('knowledge.question')" :placeholder="t('knowledge.question')" maxlength="300" class="field flex-1 font-medium">
                <button class="chip" :aria-label="t('knowledge.up')" @click="move(s.items, ii, -1)">↑</button>
                <button class="chip" :aria-label="t('knowledge.down')" @click="move(s.items, ii, 1)">↓</button>
                <button class="chip text-red-700" :aria-label="t('knowledge.remove')" @click="s.items.splice(ii, 1)">✕</button>
              </div>
              <textarea v-model="it.answer" :aria-label="t('knowledge.answer')" rows="3" maxlength="2000" class="field w-full text-sm" />
              <p class="text-right text-xs" :class="it.answer.length > 1800 ? 'text-coral' : 'text-neutral-400'">{{ it.answer.length }} / 2000</p>
            </div>
            <button class="btn-secondary text-sm" data-testid="add-item" @click="addItem(s)">{{ t('knowledge.addQuestion') }}</button>
          </section>
          <button class="btn-secondary text-sm" data-testid="add-section" @click="addSection">{{ t('knowledge.addSection') }}</button>

          <label class="card block text-sm">
            <span class="mb-1 block font-medium">{{ t('knowledge.notes') }}</span>
            <textarea v-model="content.notes" name="notes" rows="3" maxlength="4000" class="field w-full" />
          </label>
        </div>

        <!-- Publish, history -->
        <aside class="space-y-4 lg:sticky lg:top-6">
          <div class="card space-y-3 text-sm">
            <label class="block">
              <span class="mb-1 block font-medium">{{ t('knowledge.publishNote') }}</span>
              <input v-model="note" name="note" maxlength="200" class="field w-full">
            </label>
            <button class="btn-primary w-full" :disabled="busy || (!doc.is_draft && !dirty)" @click="publish">{{ t('knowledge.publish') }}</button>
            <button v-if="doc.is_draft && published" class="btn-secondary w-full" :disabled="busy" data-testid="discard" @click="discard">{{ t('knowledge.discard') }}</button>
            <button v-if="doc.summary.status !== 'archived'" class="w-full text-red-700 hover:underline" :disabled="busy" data-testid="archive" @click="archive">{{ t('knowledge.archive') }}</button>
          </div>
          <div class="card space-y-2 text-sm" data-testid="revisions">
            <h2 class="font-semibold">{{ t('knowledge.revisions') }}</h2>
            <p v-if="!doc.revisions.length" class="text-neutral-500">{{ t('knowledge.noRevisions') }}</p>
            <div v-for="r in doc.revisions" :key="r.id" class="rounded-xl bg-card px-3 py-2">
              <p class="flex justify-between gap-2"><strong>v{{ r.version }}</strong><span class="text-xs text-neutral-500">{{ date(r.created_at) }}</span></p>
              <p v-if="r.note" class="text-neutral-600">{{ r.note }}</p>
              <p class="text-xs text-neutral-500">{{ r.created_by ?? '–' }}</p>
              <button class="mt-1 text-xs text-indigo hover:text-coral" :disabled="busy" @click="restore(r.id, r.version)">{{ t('knowledge.restore') }}</button>
            </div>
          </div>
        </aside>
      </div>
    </template>
  </main>
</template>
