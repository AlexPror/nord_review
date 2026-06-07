<script setup lang="ts">
import { RouterView } from 'vue-router'
</script>

<template>
  <div class="nr-app">
    <RouterView />
  </div>
</template>

<style scoped>
.nr-app {
  min-height: 100dvh;
  background: var(--nr-bg-app);
  color: var(--nr-text-primary);
  font-family: var(--nr-font);
}
</style>
