export type ComponentState = 'ok' | 'unavailable'
export type OverallState = 'ok' | 'degraded' | 'unavailable'

export interface Readiness {
  status: OverallState
  components: Record<string, ComponentState>
}

/** Readiness returns 503 with a JSON body when the DB is down, so we parse both 200 and 503. */
export async function fetchReadiness(signal?: AbortSignal): Promise<Readiness> {
  const res = await fetch('/health/ready', { signal })
  if (res.status !== 200 && res.status !== 503) {
    throw new Error(`Unexpected status ${res.status}`)
  }
  return (await res.json()) as Readiness
}
