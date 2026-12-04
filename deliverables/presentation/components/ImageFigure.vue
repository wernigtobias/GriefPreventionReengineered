<script setup lang="ts">
defineProps<{
  path: string
  alt?: string
  width: string | number
}>()
</script>

<template>
  <figure class="flex flex-col items-center">
    <img :src="path" :alt="alt" :style="{ width }">
    <figcaption v-if="alt" class="mt-2 text-sm text-slate-500">{{ alt }}</figcaption>
  </figure>
</template>
