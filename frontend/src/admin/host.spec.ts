import { describe, expect, it } from 'vitest'

import { adminBase, adminHref, isAdminHost, shopHref } from './host'

const loc = (href: string) => new URL(href) as unknown as Location

describe('admin host helpers', () => {
  it('detects the admin host only when one is configured', () => {
    expect(isAdminHost('admin.prnt.cz', 'admin.prnt.cz')).toBe(true)
    expect(isAdminHost('prnt.cz', 'admin.prnt.cz')).toBe(false)
    expect(isAdminHost('localhost', '')).toBe(false)
  })

  it('builds the prefix and the cross-host links', () => {
    expect(adminBase(true)).toBe('')
    expect(adminBase(false)).toBe('/admin')
    expect(adminHref('', loc('http://localhost:5173/x'))).toBe('/admin')
    expect(adminHref('admin.prnt.cz', loc('https://prnt.cz/studio'))).toBe('https://admin.prnt.cz/')
    expect(adminHref('admin.localhost', loc('http://localhost:5173/'))).toBe('http://admin.localhost:5173/')
    expect(shopHref(false, loc('http://localhost:5173/admin'))).toBe('/')
    expect(shopHref(true, loc('https://admin.prnt.cz/orders/1'))).toBe('https://prnt.cz/')
  })
})
