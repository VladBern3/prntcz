<script setup lang="ts">
/**
 * prnter's knowledge base (M13): the documents, a new empty one, reindex, and file upload.
 * An upload (PDF/TXT via Claude, knowledge Markdown directly) always lands as a draft.
 */
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

import { api, ApiError } from '../../api/http'
import type { ImportResult, IndexReport, KnowledgeDetail, KnowledgeSummary } from '../../api/types'
import { usd } from './format'

const { t, locale } = useI18n()
const router = useRouter()

const docs = ref<KnowledgeSummary[] | null>(null)
const loadError = ref(false)
const notice = ref<{ ok: boolean; text: string } | null>(null)
const busy = ref(false)

const file = ref<File | null>(null)
const target = ref('')
const title = ref('')
const language = ref<'cs' | 'en'>('cs')
const category = ref('general')
const uploading = ref(false)
const uploadError = ref<string | null>(null)
const result = ref<ImportResult | null>(null)

async function load() {
  try {
    docs.value = await api<KnowledgeSummary[]>('/admin/knowledge')
  } catch {
    loadError.value = true
  }
}
onMounted(load)

async function createDoc() {
  busy.value = true
  try {
    const d = await api<KnowledgeDetail>('/admin/knowledge', {
      json: { meta: { title: t('knowledge.newDoc'), language: locale.value === 'cs' ? 'cs' : 'en', category: 'general' } },
    })
    await router.push({ name: 'admin-knowledge-doc', params: { id: d.summary.id } })
  } catch {
    notice.value = { ok: false, text: t('knowledge.errors.generic') }
  } finally {
    busy.value = false
  }
}

async function reindex() {
  busy.value = true
  try {
    const r = await api<IndexReport>('/admin/knowledge/reindex', { method: 'POST' })
    notice.value = r.indexed
      ? { ok: true, text: t('knowledge.reindexDone', { ...r }) }
      : { ok: false, text: t('knowledge.reindexFailed', { error: r.error }) }
  } catch {
    notice.value = { ok: false, text: t('knowledge.errors.generic') }
  } finally {
    busy.value = false
  }
}

function errorText(e: unknown): string {
  if (!(e instanceof ApiError) || typeof e.detail !== 'string') return t('knowledge.errors.generic')
  if (e.detail.startsWith('llm_')) return t('knowledge.errors.llm', { code: e.detail.slice(4) })
  return UPLOAD_ERRORS.includes(e.detail) ? t(`knowledge.errors.${e.detail}`) : t('knowledge.errors.generic')
}
const UPLOAD_ERRORS = ['too_large', 'unsupported_type', 'encrypted', 'too_many_pages', 'unreadable', 'no_text', 'too_long', 'no_result']

function pick(e: Event) {
  file.value = (e.target as HTMLInputElement).files?.[0] ?? null
  result.value = null
  uploadError.value = null
}

async function upload() {
  if (!file.value) return
  uploading.value = true
  uploadError.value = null
  result.value = null
  const form = new FormData()
  form.append('file', file.value)
  if (target.value) form.append('doc_id', target.value)
  else {
    if (title.value.trim()) form.append('title', title.value.trim())
    form.append('language', language.value)
    form.append('category', category.value)
  }
  try {
    result.value = await api<ImportResult>('/admin/knowledge/import', { form })
    await load()
  } catch (e) {
    uploadError.value = errorText(e)
  } finally {
    uploading.value = false
  }
}

const date = (iso: string) =>
  new Date(iso).toLocaleString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'short', timeStyle: 'short' })

const STATUS_CLASS = {
  draft: 'bg-amber-100 text-amber-800',
  published: 'bg-emerald-100 text-emerald-800',
  archived: 'bg-neutral-100 text-neutral-600',
} as const
</script>

<template>
  <main class="page max-w-6xl space-y-6">
    <header class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="page-title">{{ t('knowledge.title') }}</h1>
        <p class="mt-1 text-sm text-neutral-500">{{ t('knowledge.intro') }}</p>
      </div>
      <div class="flex gap-2">
        <button class="btn-secondary text-sm" :disabled="busy" data-testid="reindex" @click="reindex">{{ t('knowledge.reindex') }}</button>
        <button class="btn-primary text-sm" :disabled="busy" data-testid="new-doc" @click="createDoc">{{ t('knowledge.newDoc') }}</button>
      </div>
    </header>

    <p v-if="notice" :class="notice.ok ? 'text-emerald-700' : 'text-red-700'" role="status">{{ notice.text }}</p>
    <p v-if="loadError" class="text-red-700" role="alert">{{ t('admin.loadError') }}</p>
    <p v-else-if="docs && !docs.length" class="text-neutral-500">{{ t('knowledge.empty') }}</p>

    <div v-if="docs?.length" class="card overflow-x-auto p-0">
      <table class="w-full text-left text-sm [&_td]:px-4 [&_th]:px-4" data-testid="docs">
        <thead class="border-b border-neutral-100 bg-card text-neutral-500">
          <tr>
            <th class="py-3">{{ t('knowledge.cols.id') }}</th>
            <th>{{ t('knowledge.cols.title') }}</th>
            <th>{{ t('knowledge.cols.status') }}</th>
            <th>{{ t('knowledge.cols.version') }}</th>
            <th class="text-right">{{ t('knowledge.cols.questions') }}</th>
            <th>{{ t('knowledge.cols.updated') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in docs" :key="d.id" class="border-b border-neutral-100 transition hover:bg-card">
            <td class="py-3 font-mono whitespace-nowrap">
              <RouterLink :to="{ name: 'admin-knowledge-doc', params: { id: d.id } }" class="font-semibold hover:text-coral">{{ d.id }}</RouterLink>
            </td>
            <td>
              <RouterLink :to="{ name: 'admin-knowledge-doc', params: { id: d.id } }" class="hover:text-coral">{{ d.title }}</RouterLink>
            </td>
            <td class="space-x-1 whitespace-nowrap">
              <span class="rounded-full px-2 py-0.5 text-xs font-semibold" :class="STATUS_CLASS[d.status]">{{ t(`knowledge.status.${d.status}`) }}</span>
              <span v-if="d.has_draft && d.status !== 'draft'" class="rounded-full bg-sky-soft px-2 py-0.5 text-xs text-indigo">{{ t('knowledge.hasDraft') }}</span>
            </td>
            <td>{{ d.version }}</td>
            <td class="text-right">{{ d.questions }}</td>
            <td class="whitespace-nowrap text-neutral-500">{{ date(d.updated_at) }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <section class="card space-y-4" data-testid="upload">
      <div>
        <h2 class="text-lg font-semibold">{{ t('knowledge.upload.title') }}</h2>
        <p class="mt-1 text-sm text-neutral-500">{{ t('knowledge.upload.hint') }}</p>
      </div>
      <form class="grid gap-4 sm:grid-cols-2" @submit.prevent="upload">
        <label class="block text-sm sm:col-span-2">
          <span class="mb-1 block font-medium">{{ t('knowledge.upload.file') }}</span>
          <input type="file" name="file" accept=".pdf,.md,.txt,application/pdf,text/plain,text/markdown" class="field w-full" @change="pick">
        </label>
        <label class="block text-sm sm:col-span-2">
          <span class="mb-1 block font-medium">{{ t('knowledge.upload.target') }}</span>
          <select v-model="target" name="target" class="field w-full">
            <option value="">{{ t('knowledge.upload.targetNew') }}</option>
            <option v-for="d in docs ?? []" :key="d.id" :value="d.id">{{ t('knowledge.upload.targetDoc', { id: d.id, title: d.title }) }}</option>
          </select>
        </label>
        <template v-if="!target">
          <label class="block text-sm sm:col-span-2">
            <span class="mb-1 block font-medium">{{ t('knowledge.upload.docTitle') }}</span>
            <input v-model="title" name="title" maxlength="200" class="field w-full">
          </label>
          <label class="block text-sm">
            <span class="mb-1 block font-medium">{{ t('knowledge.upload.language') }}</span>
            <select v-model="language" name="language" class="field w-full">
              <option value="cs">čeština</option>
              <option value="en">English</option>
            </select>
          </label>
          <label class="block text-sm">
            <span class="mb-1 block font-medium">{{ t('knowledge.upload.category') }}</span>
            <input v-model="category" name="category" pattern="[a-z][a-z0-9\-]{0,39}" class="field w-full">
          </label>
        </template>
        <div class="flex items-center gap-3 sm:col-span-2">
          <button class="btn-primary" :disabled="!file || uploading" data-testid="upload-submit">{{ t('knowledge.upload.submit') }}</button>
          <span v-if="uploading" class="text-sm text-neutral-500" role="status">{{ t('knowledge.upload.converting') }}</span>
        </div>
      </form>

      <p v-if="uploadError" class="text-red-700" role="alert">{{ uploadError }}</p>
      <div v-if="result" class="space-y-2 rounded-xl bg-sky-soft p-4 text-sm" data-testid="import-result">
        <p class="font-semibold">{{ t('knowledge.upload.done', { id: result.id, n: result.questions }) }}</p>
        <p>
          {{ result.method === 'markdown' ? t('knowledge.upload.free') : t('knowledge.upload.cost', { cost: result.cost_usd === null ? '–' : usd(result.cost_usd), model: result.model }) }}
        </p>
        <template v-if="result.warnings.length">
          <p class="font-medium">{{ t('knowledge.upload.warnings') }}</p>
          <ul class="list-disc pl-5">
            <li v-for="(w, i) in result.warnings" :key="i">{{ w }}</li>
          </ul>
        </template>
        <RouterLink :to="{ name: 'admin-knowledge-doc', params: { id: result.id } }" class="btn-primary inline-block text-sm">{{ t('knowledge.upload.open') }}</RouterLink>
      </div>
    </section>
  </main>
</template>
