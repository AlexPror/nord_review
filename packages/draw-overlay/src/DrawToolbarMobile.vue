<script setup lang="ts">
import { DRAW_COLORS } from './constants'
import { useDrawOverlayStore } from './useDrawOverlayStore'

defineProps<{
  page: number
  compact?: boolean
}>()

const store = useDrawOverlayStore()

const tools = [
  { id: 'arrow' as const, label: '→', title: 'Стрелка' },
  { id: 'line' as const, label: '—', title: 'Линия' },
  { id: 'brush' as const, label: '✎', title: 'Кисть' },
  { id: 'rect' as const, label: '□', title: 'Рамка' },
  { id: 'text' as const, label: 'T', title: 'Текст' },
]
</script>

<template>
  <div class="nr-draw-toolbar" :class="{ 'nr-draw-toolbar--compact': compact }">
    <div class="nr-draw-toolbar__tools">
      <button
        v-for="t in tools"
        :key="t.id"
        type="button"
        class="nr-draw-toolbar__btn"
        :class="{ 'nr-draw-toolbar__btn--active': store.activeTool === t.id }"
        :title="t.title"
        :aria-label="t.title"
        @click="store.setTool(t.id)"
      >
        {{ t.label }}
      </button>
    </div>

    <div class="nr-draw-toolbar__colors">
      <button
        v-for="c in DRAW_COLORS"
        :key="c.id"
        type="button"
        class="nr-draw-toolbar__color"
        :class="{ 'nr-draw-toolbar__color--active': store.activeColor === c.value }"
        :style="{ background: c.value, borderColor: c.value === '#ffffff' ? '#888' : c.value }"
        :title="c.label"
        :aria-label="c.label"
        @click="store.activeColor = c.value"
      />
    </div>

    <div class="nr-draw-toolbar__actions">
      <button type="button" class="nr-draw-toolbar__btn" title="Отменить" @click="store.undo()">↶</button>
      <button type="button" class="nr-draw-toolbar__btn" title="Очистить страницу" @click="store.clearPage(page)">
        ⌫
      </button>
    </div>
  </div>
  <p v-if="!compact" class="nr-draw-hint">
    Текст: рамка мышью → ввод → перетаскивание без инструмента → двойной клик для правки. Разметка не сохраняется.
  </p>
</template>

<style scoped>
.nr-draw-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: center;
  width: 100%;
  padding: 4px 0;
}

.nr-draw-toolbar__tools,
.nr-draw-toolbar__colors,
.nr-draw-toolbar__actions {
  display: flex;
  gap: 6px;
  align-items: center;
}

.nr-draw-toolbar__btn {
  min-width: var(--nr-touch-min, 44px);
  min-height: var(--nr-touch-min, 44px);
  padding: 0 10px;
  border: 2px solid transparent;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.08);
  color: var(--nr-text-primary, #eef2f7);
  font-size: 1.125rem;
  font-weight: 700;
  cursor: pointer;
}

.nr-draw-toolbar__btn--active {
  border-color: var(--nr-accent, #2d6cdf);
  background: rgba(45, 108, 223, 0.25);
}

.nr-draw-toolbar__color {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid transparent;
  cursor: pointer;
  padding: 0;
}

.nr-draw-toolbar__color--active {
  box-shadow: 0 0 0 2px var(--nr-bg-app), 0 0 0 4px var(--nr-accent);
}

.nr-draw-toolbar--compact .nr-draw-toolbar__btn {
  min-width: 36px;
  min-height: 36px;
  padding: 0 8px;
  font-size: 1rem;
}

.nr-draw-toolbar--compact .nr-draw-toolbar__color {
  width: 28px;
  height: 28px;
}

.nr-draw-toolbar--compact {
  gap: 6px;
  padding: 2px 0;
}

.nr-draw-hint {
  width: 100%;
  margin: 0;
  padding: 0 8px 4px;
  text-align: center;
  font-size: 0.7rem;
  color: var(--nr-text-muted, #8fa3bc);
  line-height: 1.3;
}
</style>

