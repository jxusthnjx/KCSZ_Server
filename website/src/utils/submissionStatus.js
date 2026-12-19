import { getsubmissionstatus } from '@/api/manage_api'

const CACHE_TTL = 30 * 1000

let cachedEnabled = null
let expiresAt = 0
let pendingRequest = null

function parseEnabled(res) {
  return Boolean(res && res.code === 200 && res.data && res.data.submission_enabled)
}

export async function fetchSubmissionStatus({ force = false } = {}) {
  if (!force && cachedEnabled !== null && Date.now() < expiresAt) {
    return cachedEnabled
  }
  if (pendingRequest) return pendingRequest
  pendingRequest = getsubmissionstatus()
    .then((res) => {
      const enabled = parseEnabled(res)
      cachedEnabled = enabled
      expiresAt = Date.now() + CACHE_TTL
      return enabled
    })
    .catch(() => false)
    .finally(() => {
      pendingRequest = null
    })
  return pendingRequest
}

export function setSubmissionStatusCache(enabled) {
  cachedEnabled = Boolean(enabled)
  expiresAt = Date.now() + CACHE_TTL
}
