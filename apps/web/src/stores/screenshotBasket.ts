import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { ScreenshotItem } from '@nordreview/shared'

export const useScreenshotBasketStore = defineStore('screenshotBasket', () => {
  const items = ref<ScreenshotItem[]>([])

  const count = computed(() => items.value.length)

  function add(item: ScreenshotItem) {
    items.value = [...items.value, item]
  }

  function remove(id: string) {
    items.value = items.value.filter((i) => i.id !== id)
  }

  function clear() {
    items.value = []
  }

  return { items, count, add, remove, clear }
})
