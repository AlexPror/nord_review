<script setup lang="ts">
defineProps<{
  large?: boolean
}>()
</script>

<template>
  <img
    src="/logo-nr.svg"
    alt="NordReview NR"
    :width="large ? 64 : 40"
    :height="large ? 64 : 40"
    class="nr-logo"
  />
</template>

<style scoped>
.nr-logo {
  display: block;
  flex-shrink: 0;
}
</style>
