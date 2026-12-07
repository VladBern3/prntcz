import { defineStore } from 'pinia'
import { ref } from 'vue'

import { api } from '../api/http'
import type { Me, Permission } from '../api/types'

export const useSession = defineStore('session', () => {
  const me = ref<Me | null>(null)
  let pending: Promise<Me> | null = null

  /** UI only (show/hide); the API enforces permissions itself. */
  const can = (p: Permission) => me.value?.permissions?.includes(p) ?? false

  /** Ensure a (guest) session exists; safe to call from many places at once. */
  function ensure(): Promise<Me> {
    if (me.value) return Promise.resolve(me.value)
    pending ??= api<Me>('/auth/guest', { method: 'POST' })
      .then((m) => (me.value = m))
      .finally(() => (pending = null))
    return pending
  }

  async function login(email: string, password: string) {
    me.value = await api<Me>('/auth/login', { json: { email, password } })
  }

  async function register(email: string, password: string) {
    me.value = await api<Me>('/auth/register', { json: { email, password } })
  }

  async function logout() {
    await api('/auth/logout', { method: 'POST' })
    me.value = null
    await ensure()
  }

  /** "Delete my data": irreversible. Signed-in customers confirm with their password. */
  async function erase(password?: string): Promise<Record<string, number>> {
    const r = await api<{ deleted: Record<string, number> }>('/auth/erase', {
      json: password ? { password } : {},
    })
    me.value = null
    localStorage.removeItem('prnter.conversation') // the chat it pointed to is gone
    return r.deleted
  }

  return { me, can, ensure, login, register, logout, erase }
})
