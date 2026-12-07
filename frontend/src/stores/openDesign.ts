import { defineStore } from 'pinia'
import { ref } from 'vue'

import type { Design } from '../api/types'

/**
 * The design currently open in the designer, shared with the chat widget.
 * The chat sends `designId` with each message (the backend checks ownership), and applies
 * prnter's proposals through the normal design API; the designer picks them up via `applied`.
 */
export const useOpenDesign = defineStore('openDesign', () => {
  const designId = ref<string | null>(null)
  const dirty = ref(false) // unsaved edits in the designer
  const applied = ref<Design | null>(null) // last change applied from the chat

  function open(id: string | null) {
    designId.value = id
  }

  function close() {
    designId.value = null
    dirty.value = false
  }

  function markApplied(design: Design) {
    applied.value = design
  }

  return { designId, dirty, applied, open, close, markApplied }
})
