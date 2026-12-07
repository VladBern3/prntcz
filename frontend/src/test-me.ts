/** Test helper: a `Me` as the API returns it (mirrors backend app/core/permissions.py). */
import type { Me, Permission, Role } from './api/types'

const WORKER: Permission[] = ['admin.access', 'orders.manage', 'orders.view']
const ADMIN: Permission[] = [...WORKER, 'catalog.manage', 'chats.view', 'knowledge.manage', 'metrics.view', 'roles.assign', 'users.view']

export const PERMISSIONS: Record<Role, Permission[]> = {
  guest: [],
  user: [],
  worker: WORKER,
  admin: ADMIN,
  super_admin: ADMIN,
}

export function meAs(role: Role, email: string | null = role === 'guest' ? null : `${role}@example.com`): Me {
  return { role, email, permissions: [...PERMISSIONS[role]].sort() }
}
