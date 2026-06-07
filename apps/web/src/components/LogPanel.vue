<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { logger, type LogLevel } from '@nordreview/shared'

const logText = ref('')
const logMode = ref<'full' | 'normal' | 'quiet'>(
  logger.getMinLevel() === 'debug'
    ? 'full'
    : logger.getMinLevel() === 'warn'
      ? 'quiet'
      : 'normal',
)
let unbind: (() => void) | null = null

function appendLine(line: string) {
  logText.value += (logText.value ? '\n' : '') + line
}

function loadInitial() {
  logText.value = logger.getText()
}

function saveLog() {
  const text = logger.getText()
  if (!text.trim()) {
    alert('В логе нет данных для сохранения.')
    return
  }
  const stamp = new Date().toISOString().slice(0, 19).replace(/[-:T]/g, '-').replace(/\..*/, '')
  const name = `nordreview_${stamp}.log`
  const blob = new Blob([text], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = name
  a.click()
  URL.revokeObjectURL(url)
  logger.info('LogPanel', `Лог сохранён: ${name}`)
}

function clearLog() {
  logger.clear()
  logText.value = ''
}

function onChangeLogMode() {
  const map: Record<'full' | 'normal' | 'quiet', LogLevel> = {
    full: 'debug',
    normal: 'info',
    quiet: 'warn',
  }
  logger.setMinLevel(map[logMode.value])
  logger.info('LogPanel', `Режим лога: ${logMode.value}`)
}

onMounted(() => {
  loadInitial()
  logger.setUiCallback(appendLine)
  unbind = () => logger.setUiCallback(null)
})

onUnmounted(() => {
  unbind?.()
})
</script>

<template>
  <div class="log-panel">
    <div class="log-toolbar">
      <label class="log-mode-label">Режим:</label>
      <select v-model="logMode" class="log-mode-select" @change="onChangeLogMode">
        <option value="full">Полный</option>
        <option value="normal">Обычный</option>
        <option value="quiet">Тихий</option>
      </select>
      <button type="button" class="log-btn" @click="saveLog">Сохранить лог</button>
      <button type="button" class="log-btn log-btn-clear" @click="clearLog">Очистить</button>
    </div>
    <textarea
      class="log-view"
      readonly
      :value="logText"
      placeholder="Логи загрузки и выполнения появятся здесь…"
      spellcheck="false"
    />
  </div>
</template>

<style scoped>
.log-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
  background: var(--nr-bg-app);
}

.log-toolbar {
  flex-shrink: 0;
  padding: 8px 12px;
  background: var(--nr-bg-surface);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.log-mode-label {
  color: var(--nr-text-muted);
  font-size: 0.8125rem;
}

.log-mode-select {
  padding: 6px 8px;
  background: var(--nr-bg-app);
  color: var(--nr-text-primary);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: var(--nr-radius);
  font-size: 0.8125rem;
}

.log-btn {
  padding: 6px 12px;
  font-size: 0.8125rem;
  background: rgba(255, 255, 255, 0.1);
  color: var(--nr-text-primary);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--nr-radius);
  cursor: pointer;
}

.log-btn:hover {
  background: rgba(255, 255, 255, 0.16);
}

.log-btn-clear {
  background: rgba(200, 80, 80, 0.2);
  border-color: rgba(200, 80, 80, 0.35);
}

.log-view {
  flex: 1;
  min-height: 280px;
  margin: 0;
  padding: 12px;
  font-family: Consolas, 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.45;
  color: #d4d4d4;
  background: #1a1f26;
  border: none;
  resize: vertical;
  white-space: pre;
  overflow-wrap: normal;
  overflow-x: auto;
}

.log-view::placeholder {
  color: #666;
}
</style>
