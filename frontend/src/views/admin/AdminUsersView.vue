<script setup lang="ts">
/**
 * Registered users and their roles. The API decides who may change what (admins: user/worker;
 * super admins: everything; nobody their own role) and returns it as `manageable` and
 * `assignable_roles`; this page only reflects it.
 */
import { onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'

import { api, ApiError } from '../../api/http'
import type { AssignableRole, Role } from '../../api/types'
import { useSession } from '../../stores/session'

interface UserRow {
  id: string
  email: string
  role: AssignableRole
  created_at: string
  last_login: string | null
  manageable: boolean
}
interface UserList {
  items: UserRow[]
  total: number
  assignable_roles: AssignableRole[]
}

const ROLES: AssignableRole[] = ['super_admin', 'admin', 'worker', 'user']
const BADGE: Record<Role, string> = {
  super_admin: 'bg-night text-white',
  admin: 'bg-coral text-white',
  worker: 'bg-sky-soft text-indigo',
  user: 'bg-neutral-100 text-neutral-700',
  guest: 'bg-neutral-100 text-neutral-500',
}

const { t, locale } = useI18n()
const session = useSession()

const data = ref<UserList | null>(null)
const q = ref('')
const filter = ref<AssignableRole | ''>('')
const pending = reactive<Record<string, AssignableRole>>({})
const busy = ref<string | null>(null)
const notice = ref<{ ok: boolean; text: string } | null>(null)
const loadError = ref(false)

async function load() {
  loadError.value = false
  const params = new URLSearchParams()
  if (q.value.trim()) params.set('q', q.value.trim())
  if (filter.value) params.set('role', filter.value)
  try {
    data.value = await api<UserList>(`/admin/users?${params}`)
  } catch {
    loadError.value = true
  }
}
onMounted(load)
watch(filter, load)

const options = (u: UserRow) => ROLES.filter((r) => r === u.role || data.value?.assignable_roles.includes(r))
const roleName = (r: Role) => t(`roles.${r}.name`)

async function save(u: UserRow) {
  const role = pending[u.id]
  if (!role || role === u.role) return
  if (!window.confirm(t('users.confirm', { email: u.email, from: roleName(u.role), to: roleName(role) }))) return
  busy.value = u.id
  notice.value = null
  try {
    const out = await api<UserRow>(`/admin/users/${u.id}/role`, { method: 'PATCH', json: { role } })
    Object.assign(u, out)
    delete pending[u.id]
    notice.value = { ok: true, text: t('users.changed', { email: u.email, role: roleName(out.role) }) }
  } catch (e) {
    const code = e instanceof ApiError && typeof e.detail === 'string' ? e.detail : ''
    notice.value = { ok: false, text: ['own_role', 'not_allowed'].includes(code) ? t(`users.errors.${code}`) : t('admin.loadError') }
  } finally {
    busy.value = null
  }
}

const date = (iso: string | null) =>
  iso ? new Date(iso).toLocaleString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'short', timeStyle: 'short' }) : '–'
</script>

<template>
  <main class="page max-w-6xl space-y-6">
    <header>
      <h1 class="page-title">{{ t('users.title') }}</h1>
      <p class="mt-1 text-sm text-neutral-500">{{ t('users.intro') }}</p>
    </header>

    <section class="grid gap-3 sm:grid-cols-2 lg:grid-cols-5" data-testid="roles-legend">
      <div v-for="r in ['guest', ...ROLES].reverse() as Role[]" :key="r" class="card p-4 text-sm">
        <span class="rounded-full px-2 py-0.5 text-xs font-semibold" :class="BADGE[r]">{{ roleName(r) }}</span>
        <p class="mt-2 text-neutral-600">{{ t(`roles.${r}.desc`) }}</p>
      </div>
    </section>

    <div class="flex flex-wrap items-center gap-3">
      <div class="flex flex-wrap gap-2" role="group" :aria-label="t('users.filter')">
        <button :class="['chip', !filter && 'chip-active']" @click="filter = ''">{{ t('chats.all') }}</button>
        <button v-for="r in ROLES" :key="r" :class="['chip', filter === r && 'chip-active']" :data-testid="`filter-${r}`" @click="filter = r">
          {{ roleName(r) }}
        </button>
      </div>
      <form class="ml-auto flex gap-2" @submit.prevent="load">
        <input v-model="q" name="q" :placeholder="t('users.search')" class="field w-64 text-sm">
        <button class="btn-secondary text-sm">{{ t('admin.find') }}</button>
      </form>
    </div>

    <p v-if="notice" :class="notice.ok ? 'text-emerald-700' : 'text-red-700'" role="status" data-testid="notice">{{ notice.text }}</p>
    <p v-if="loadError" class="text-red-700" role="alert">{{ t('admin.loadError') }}</p>
    <p v-else-if="data && !data.items.length" class="text-neutral-500">{{ t('users.empty') }}</p>

    <div v-if="data?.items.length" class="card overflow-x-auto p-0">
      <table class="w-full text-left text-sm [&_td]:px-4 [&_th]:px-4" data-testid="users">
        <thead class="border-b border-neutral-100 bg-card text-neutral-500">
          <tr>
            <th class="py-3">{{ t('users.email') }}</th>
            <th>{{ t('users.role') }}</th>
            <th>{{ t('users.registered') }}</th>
            <th>{{ t('users.lastLogin') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in data.items" :key="u.id" class="border-b border-neutral-100" :data-testid="`user-${u.email}`">
            <td class="py-3 font-medium">
              {{ u.email }}
              <span v-if="u.email === session.me?.email" class="ml-1 text-xs text-neutral-500">({{ t('users.you') }})</span>
            </td>
            <td>
              <div v-if="u.manageable" class="flex items-center gap-2">
                <select
                  :value="pending[u.id] ?? u.role"
                  class="field py-1 text-sm"
                  :aria-label="t('users.roleOf', { email: u.email })"
                  @change="pending[u.id] = ($event.target as HTMLSelectElement).value as AssignableRole"
                >
                  <option v-for="r in options(u)" :key="r" :value="r">{{ roleName(r) }}</option>
                </select>
                <button
                  v-if="pending[u.id] && pending[u.id] !== u.role"
                  class="btn-primary px-3 py-1 text-sm"
                  :disabled="busy === u.id"
                  data-testid="save-role"
                  @click="save(u)"
                >
                  {{ t('users.save') }}
                </button>
              </div>
              <span v-else class="rounded-full px-2 py-0.5 text-xs font-semibold" :class="BADGE[u.role]" :title="t('users.locked')">{{ roleName(u.role) }}</span>
            </td>
            <td class="whitespace-nowrap text-neutral-500">{{ date(u.created_at) }}</td>
            <td class="whitespace-nowrap text-neutral-500">{{ date(u.last_login) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-if="data" class="text-xs text-neutral-500">{{ t('users.footer', { shown: data.items.length, total: data.total }) }}</p>
  </main>
</template>
