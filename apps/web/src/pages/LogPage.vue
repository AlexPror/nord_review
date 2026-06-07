<script setup lang="ts">
import { RouterLink } from 'vue-router'
import NrLogo from '../components/NrLogo.vue'
import LogPanel from '../components/LogPanel.vue'
</script>

<template>
  <main class="log-page">
    <header class="log-page__header">
      <NrLogo />
      <div>
        <h1>Лог выполнения</h1>
        <p class="log-page__sub">Отладка NordReview · формат как в 3d_viewer</p>
      </div>
    </header>
    <div class="log-page__panel">
      <LogPanel />
    </div>
    <RouterLink to="/" class="log-page__back">← На главную</RouterLink>
  </main>
</template>

<style scoped>
.log-page {
  display: flex;
  flex-direction: column;
  max-width: 960px;
  margin: 0 auto;
  padding: 16px;
  min-height: 100dvh;
  box-sizing: border-box;
}

.log-page__header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.log-page__header h1 {
  margin: 0;
  font-size: 1.25rem;
}

.log-page__sub {
  margin: 4px 0 0;
  font-size: 0.8125rem;
  color: var(--nr-text-muted);
}

.log-page__panel {
  flex: 1;
  min-height: 0;
  border-radius: var(--nr-radius);
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.log-page__back {
  margin-top: 12px;
  color: var(--nr-accent);
  font-size: 0.875rem;
}
</style>
