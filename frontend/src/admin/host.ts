/**
 * Where the admin lives. Today: the `/admin` prefix on the shop's host. With hosting:
 * `VITE_ADMIN_HOST=admin.prnt.cz` (build time) serves the admin at the root of that host and
 * removes `/admin` from the shop. Same SPA build, same API (nginx proxies `/api` on both hosts);
 * the session cookie is host-only, so the admin host has its own sign-in.
 * Dev: `VITE_ADMIN_HOST=admin.localhost` and open http://admin.localhost:5173.
 */
export const ADMIN_HOST: string = import.meta.env.VITE_ADMIN_HOST ?? ''

export function isAdminHost(hostname: string = window.location.hostname, adminHost = ADMIN_HOST): boolean {
  return adminHost !== '' && hostname === adminHost
}

/** Path prefix of the admin routes on the current host. */
export function adminBase(onAdminHost: boolean): string {
  return onAdminHost ? '' : '/admin'
}

/** Link to the admin from the shop: another host when configured, else the `/admin` prefix. */
export function adminHref(adminHost = ADMIN_HOST, loc: Location = window.location): string {
  return adminHost ? `${loc.protocol}//${adminHost}${loc.port ? `:${loc.port}` : ''}/` : '/admin'
}

/** Link back to the shop from the admin: the admin host minus its `admin.` label. */
export function shopHref(onAdminHost: boolean, loc: Location = window.location): string {
  if (!onAdminHost) return '/'
  const host = loc.hostname.replace(/^admin\./, '')
  return `${loc.protocol}//${host}${loc.port ? `:${loc.port}` : ''}/`
}
