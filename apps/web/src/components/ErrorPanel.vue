<script setup lang="ts">
defineProps<{
  message: string
  requestId?: string
  code?: string
}>()
</script>

<template>
  <div class="error-panel" role="alert">
    <p class="error-panel__message">{{ message }}</p>
    <p v-if="requestId" class="error-panel__rid">
      Код для IT: <code>{{ requestId }}</code>
    </p>
    <p v-if="code" class="error-panel__code">{{ code }}</p>
  </div>
</template>

<style scoped>
.error-panel {
  background: rgba(230, 57, 70, 0.12);
  border: 1px solid rgba(230, 57, 70, 0.35);
  border-radius: var(--nr-radius);
  padding: 12px 16px;
}

.error-panel__message {
  margin: 0;
  color: var(--nr-text-primary);
  font-size: 0.9375rem;
}

.error-panel__rid {
  margin: 8px 0 0;
  font-size: 0.8125rem;
  color: var(--nr-text-muted);
}

.error-panel__rid code {
  font-family: ui-monospace, monospace;
  color: var(--nr-text-primary);
}

.error-panel__code {
  margin: 4px 0 0;
  font-size: 0.75rem;
  color: var(--nr-text-muted);
}
</style>
