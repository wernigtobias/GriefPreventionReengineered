<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'

const { $slidev } = useSlideContext()

const items = computed<string[]>(() => {
  const list = ($slidev.configs as Record<string, unknown>).plan
  return Array.isArray(list) ? list.map(String) : []
})
</script>

<template>
  <ol>
    <li v-for="item in items" :key="item">
      {{ item }}
    </li>
  </ol>
</template>
